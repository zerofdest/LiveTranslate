import labels from './strings.json'
import { reactive, ref, shallowRef } from 'vue'
import { invoke } from '@tauri-apps/api/core'
import { emitTo } from '@tauri-apps/api/event'
import { getCurrentWindow } from '@tauri-apps/api/window'
import { open } from '@tauri-apps/plugin-dialog'

export const win = getCurrentWindow()
export const view = win.label
export const native = invoke
export const show = label => invoke('open_window', { label })
export const quit = () => invoke('exit_app')
export const settings = shallowRef(null)
export const session = reactive({ firstRun:false, locale:'en', strings:{}, overlay:{} })
export const notice = ref('')
export const progress = shallowRef(null)
export const modal = shallowRef(null)
const waiting = new Map()
const handlers = new Map()
// Disambiguate late replies if a webview is ever recreated.
const instance = crypto.getRandomValues(new Uint32Array(1))[0].toString(36)
let requestNumber = 0
let dismissTimer

export function notify(value, delay=6500) {
  clearTimeout(dismissTimer)
  notice.value = Array.isArray(value) ? value : String(value?.message || value)
  dismissTimer = setTimeout(() => { notice.value = '' }, delay)
}
export function ask(message, choices) {
  if (modal.value) return Promise.resolve(null)
  if (view === 'main' && !session.firstRun) {
    publish('native','show')
    win.show().then(()=>win.unminimize()).then(()=>win.setFocus())
  }
  return new Promise(resolve => {
    modal.value = { message, choices, done: answer => { modal.value = null; resolve(answer) } }
  })
}
export function glossaryChoice(error) {
  return ask(uiParts('glossary_compile_error', {error}), [
    ['disable', t('glossary_disable')], ['edit', t('glossary_edit')],
  ])
}
export function t(key, values={}) {
  return String(session.strings[key] ?? key).replace(/\{([\w]+)\}/g, (match,k) => values[k] ?? match)
}
// Preserve the boundary between localized UI copy and substituted runtime data.
// Raw backend diagnostics have no such boundary and use the system font.
export function uiParts(key, values={}) {
  return String(session.strings[key] ?? key).split(/(\{[\w]+\})/g)
    .filter(Boolean).map(text => {
      const match = /^\{([\w]+)\}$/.exec(text)
      const value = match && Object.hasOwn(values, match[1]) ? values[match[1]] : null
      return value == null ? { text, data:false } : { text:String(value), data:true }
    })
}
export function validationMessage(result) {
  return result?.messageKey ? uiParts(result.messageKey, result.messageValues) : result?.message
}
export function on(name, fn) {
  if (!handlers.has(name)) handlers.set(name, new Set())
  handlers.get(name).add(fn)
  return () => handlers.get(name).delete(fn)
}
function publish(name, data) {
  for (const fn of handlers.get(name) || []) fn(data)
}
export async function connect() {
  await win.listen('backend-' + view, ({payload: msg}) => {
    if (msg.id) {
      const waiter = waiting.get(msg.id)
      if (!waiter) return
      waiting.delete(msg.id)
      clearTimeout(waiter.timer)
      if (msg.error) waiter.reject(new Error(msg.error))
      else waiter.resolve(msg.result)
      return
    }
    const {event, data} = msg
    if (event === 'progress' && progress.value) progress.value = {...progress.value, ...data}
    if (event === 'warning') notify(data.text)
    if (event === 'configStatus') session.configStatus = data
    if (event === 'settings' && view === 'main') settings.value = data
    if (event === 'settings' && view === 'settings' && settings.value)
      settings.value = {...data, models:settings.value.models}
    publish(event, data)
  })
  await win.listen('native', ({payload}) => publish('native', payload))
}
export function rpc(method, params={}) {
  const id = view + '-' + instance + '-' + (++requestNumber)
  return new Promise((resolve, reject) => {
    const fail = error => {
      clearTimeout(waiting.get(id)?.timer)
      waiting.delete(id)
      reject(new Error(String(error)))
    }
    // Validating a large ASR + translation pair can exceed 90 s on a hard disk.
    const timeout = ['validate', 'source'].includes(method) ? 600000 : 90000
    const timer = ['download', 'install', 'runtimeInstall'].includes(method) ? null
      : setTimeout(() => fail('Timeout · ' + method), timeout)
    waiting.set(id, {resolve, reject, timer})
    invoke('request', {id, method, params}).catch(fail)
  })
}
export async function bootstrap() {
  const state = await rpc('bootstrap')
  const {strings, firstRun, locale, overlay} = state
  Object.assign(session, {strings:{...labels.en,...labels[locale],...strings}, firstRun, locale, overlay, configStatus:state.configStatus})
  document.documentElement.lang = locale.replace('_','-')
  settings.value = state.settings
  return state.meta
}
export async function pick(kind, defaultPath) {
  const filters = kind === 'image' ? [{name:'Images', extensions:['png','jpg','jpeg','webp','bmp']}] : undefined
  return open({directory:kind === 'folder', multiple:false, filters, defaultPath:defaultPath || undefined})
}
export async function pickRuntimeFiles(group, defaultPath) {
  const extensions = group === 'crispasr_cuda' ? ['zip','dll'] :
    group === 'crispasr' ? ['zip','gz'] : ['zip']
  return open({ directory:false, multiple:true, defaultPath:defaultPath || undefined,
    filters:[{name:t('runtime_packages'), extensions}] })
}
export async function transfer(method, params) {
  if (progress.value) throw Error(t('local_downloading'))
  progress.value = {title:params.key || '', percent:-1, installing:false}
  try { return await rpc(method, params) }
  finally { progress.value = null }
}
export const download = (group,key,directory) => transfer('download',{group,key,directory})
export async function cancelTransfer() {
  if (!progress.value) return
  progress.value = {...progress.value, cancelling:true}
  await rpc('cancel')
}
export async function apply(result) {
  if (result.warning) await ask(result.warning, [[true,t('local_close')]])
  if (result.restart) await quit()
  return result
}
export const patch = changes => rpc('patch',{changes}).then(apply)
export const sendPosition = position => emitTo('main', 'position', position)

// Position changes are asynchronous. Surface persistence errors once per
// failure, including a file that became unreadable after the app started.
let lastPositionError = ''
export async function savePosition(changes) {
  try {
    await patch(changes)
    lastPositionError = ''
  } catch (e) {
    if (lastPositionError !== e.message) notify(e)
    lastPositionError = e.message
  }
}
