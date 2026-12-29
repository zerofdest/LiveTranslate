<script setup>
import { computed, nextTick, onMounted, onUnmounted, provide, reactive, ref, shallowRef, watch } from 'vue'
import {
  AudioLines, Languages, Captions, Palette, ChartNoAxesCombined, History,
  ExternalLink, Check, Download, Copy, CircleAlert, LoaderCircle, FolderOpen,
} from '@lucide/vue'
import { rpc, t, uiParts, validationMessage, download, glossaryChoice, session, transfer, pickRuntimeFiles, ask, apply } from './bridge.js'
import UiText from './UiText.vue'
import AudioPanel from './settings/AudioPanel.vue'
import TranslationPanel from './settings/TranslationPanel.vue'
import StylePanel from './settings/StylePanel.vue'
import SubtitlePanel from './settings/SubtitlePanel.vue'
import { assetTarget, clone } from './settings/fields.js'
import { reportNames } from './settings/reports.js'

const props = defineProps({ settings: Object, meta: Object, firstRun: Boolean, initialTab: String })
const emit = defineEmits(['close','saved','ready'])
const meta = props.meta
const baseline = clone(props.settings)
// Older profiles may only specify some line properties. Present effective values
// for editing, keeping the same values in the baseline so untouched lines are not saved.
baseline.subtitle_mode.lines = baseline.subtitle_mode.lines.map(line => ({ ...meta.lineDefaults, ...line }))
const draft = reactive(clone(baseline))
const tabs = [
  ['vad_asr', AudioLines], ['translation', Languages], ['style', Palette],
  ['subtitle', Captions], ['benchmark', ChartNoAxesCombined], ['changelog', History],
]
const tab = ref(tabs.some(([key]) => key === props.initialTab) ? props.initialTab : 'vad_asr')
const scroller = ref()
watch(tab, () => { if (scroller.value) scroller.value.scrollTop = 0 })
async function navigate({language,glossary,device}) {
  if (device === 'mic_device' || device === 'audio_device') {
    tab.value = 'vad_asr'
    await nextTick()
    if (scroller.value) scroller.value.scrollTop = 0
    document.getElementById(device)?.focus()
    await refreshDevices()
    return
  }
  if (busy.value) return
  if (language && meta.uiLanguages.some(([k])=>k===language)) {
    tab.value='vad_asr'
    draft.ui_lang=language
  } else if (glossary) {
    tab.value='translation'
    await nextTick()
    document.querySelector('#glossary')?.focus()
    if (draft.llama_cpp_local.glossary_path) await openPath(draft.llama_cpp_local.glossary_path, glossary === 'edit' ? 'editGlossary' : 'glossary')
  }
}
defineExpose({navigate})
const resetPositions = ref(false)
const busy = ref(false)
const error = ref(null)
watch(() => draft.crispasr_local.neg_threshold <= draft.crispasr_local.vad_threshold, valid => {
  if (valid && error.value?.messageKey === 'crispasr_invalid_thresholds') error.value = null
})
const status = reactive({})
const fonts = shallowRef([])
const loadingFonts = ref(false)
const scanning = ref(false)
const devices = ref({ inputs: [], outputs: [] })
let closed = false
const report = e => { error.value = {message:e?.message || String(e)} }
const cancel = () => { if (!busy.value) emit('close') }
const title = computed(() => t('tab_' + tab.value))

// Preserve independent overlay/tray edits without rewriting the user's pending changes.
watch(() => props.settings, current => {
  if (!current) return
  for (const field of ['target_language', 'asr_language', 'active_model']) {
    if (field === 'active_model' && JSON.stringify(baseline.models) !== JSON.stringify(draft.models)) continue
    if (draft[field] === baseline[field]) draft[field] = baseline[field] = current[field]
  }
  for (const field of ['click_through','enabled','window_x','window_y']) {
    if (draft.subtitle_mode[field] === baseline.subtitle_mode[field]) {
      draft.subtitle_mode[field] = baseline.subtitle_mode[field] = current.subtitle_mode[field]
    }
  }
})

async function refreshDevices() {
  if (scanning.value) return
  scanning.value = true
  try { devices.value = await rpc('devices') }
  catch (e) { report(e) }
  finally { scanning.value = false }
}
async function openPath(path, kind) {
  try { await rpc('open', { path, kind }) }
  catch (e) { report(e) }
}
async function ensureFonts() {
  if (closed || loadingFonts.value || fonts.value.length) return
  loadingFonts.value = true
  try { fonts.value = await rpc('fonts') }
  catch (e) { if (!closed) report(e) }
  finally { loadingFonts.value = false }
}
onMounted(() => {
  // The editor mounts for both user actions and automatic recovery.
  ensureFonts()
  refreshDevices()
  emit('ready')
  if (meta.updateError) {
    tab.value = meta.repair === 'llama' ? 'translation' : 'vad_asr'
    report(meta.updateError)
    check(meta.repair)
  } else if (meta.repair) openRepair(meta.repair)
})
onUnmounted(() => { closed = true; finishChoice(false) })

// Only send the fields needed to probe runtime and model paths. API credentials
// never enter version-check, file, download or diagnostics calls.
function probeSettings() {
  const a = draft.crispasr_local, l = draft.llama_cpp_local
  return {
    translation_backend: draft.translation_backend,
    crispasr_local: {
      crispasr_path: a.crispasr_path, asr_model: a.asr_model, model_path: a.model_path,
      vad_model: a.vad_model,
    },
    llama_cpp_local: { llama_path: l.llama_path, model: l.model, model_path: l.model_path },
  }
}
const generations = {}
function invalidate(group) {
  generations[group] = (generations[group] || 0) + 1
  delete status[group]
  return generations[group]
}
async function check(group) {
  const generation = invalidate(group)
  const key = group === 'crispasr' ? 'crispasr_checking_version' : 'local_checking_version'
  status[group] = meta.releases[group] ? {pending:true, messageKey:key} : {pending:true, message:'…'}
  try {
    const result = await rpc('validate', { settings: probeSettings(), group })
    if (!closed && generations[group] === generation) status[group] = result[group]
  } catch (e) {
    if (!closed && generations[group] === generation) status[group] = { ready:false, message:e.message || String(e) }
  }
}

const choiceDialog = ref()
const choice = ref(null)
const copied = ref(false)
const selected = computed(() => choice.value && meta.assets[choice.value.group][choice.value.key])
let resolveChoice
function finishChoice(ok) {
  if (!resolveChoice) return
  const resolve = resolveChoice
  resolveChoice = undefined
  choiceDialog.value?.close()
  resolve(ok)
}
async function browseInstall() {
  if (!choice.value?.runtime || !resolveChoice) return
  try {
    const files = await pickRuntimeFiles(choice.value.group, choice.value.directory)
    if (Array.isArray(files) && files.length) finishChoice({files})
  } catch (e) { report(e) }
}

async function approveRuntimeUpdate() {
  const answer = await ask(t('runtime_restart_notice'),
    [[false,t('local_cancel')],[true,t('settings_confirm')]])
  if (!answer || closed) {
    if (!closed) await rpc('cancelRuntimeUpdate')
    return
  }
  // This confirmation is the settings commit as well as the install approval.
  const submit = () => rpc('confirmRuntimeUpdate', {
    settings:clone(draft), baseline, resetPositions:resetPositions.value
  })
  let result = await submit()
  if (result.glossaryError) {
    const action = await glossaryChoice(result.glossaryError)
    if (!action || closed) {
      if (!closed) await rpc('cancelRuntimeUpdate')
      return
    }
    if (action === 'edit') {
      await rpc('cancelRuntimeUpdate')
      busy.value = false
      await navigate({glossary:'edit'})
      return
    }
    draft.llama_cpp_local.glossary_path = ''
    result = await submit()
    if (result.glossaryError) throw Error(result.glossaryError)
  }
  // A pending settings ACK is retried by the existing maintenance loop.
  await apply(result)
}

async function copyLink() {
  try {
    const files = selected.value.components || [selected.value]
    await navigator.clipboard.writeText(files.map(file => file.url).join('\n'))
    copied.value = true
  } catch (e) { report(e) }
}
async function promptRepair(group, attempted) {
  const result = status[group]
  const target = result.repair || group
  error.value = result.repair ? result.cuda : result
  tab.value = ['llama','translation'].includes(group) ? 'translation' : 'vad_asr'
  await nextTick()
  document.getElementById('asset-' + group)?.scrollIntoView({ block:'center' })
  if (attempted.has(target) || !await chooseDownload(target, true)) return false
  attempted.add(target)
  error.value = null
  return true
}

async function openRepair(group) {
  busy.value = true
  const attempted = new Set()
  try {
    while (!closed) {
      await check(group)
      if (closed || status[group]?.ready !== false || !await promptRepair(group, attempted)) break
    }
  } finally { busy.value = false }
}

async function chooseDownload(group, confirming = false) {
  if (closed || resolveChoice || (busy.value && !confirming)) return false
  const engine = group.replace(/_cuda$/, '')
  const [path, key] = assetTarget(draft, engine)
  const cuda = engine !== group
  const keys = Object.keys(meta.assets[group])
  const suggested = cuda ? status[engine]?.cuda?.package : status[engine]?.package
  const preferred = keys.includes(suggested) ? suggested : null
  const directory = path?.trim() || meta.folders[group]
  choice.value = { group, engine, directory, cuda, info:cuda ? status[engine]?.cuda : status[group], key:key || preferred || keys[0], runtime:!key }
  copied.value = false
  await nextTick()
  if (closed) return false
  const ok = await new Promise(resolve => {
    resolveChoice = resolve
    choiceDialog.value.showModal()
  })
  if (!ok || closed) return false
  busy.value = true
  try {
    const installed = choice.value.runtime
      ? await transfer('runtimeInstall', {group, key:choice.value.key, directory,
          ...(ok.files ? {files:ok.files} : {})})
      : await download(group, choice.value.key, directory)
    if (installed?.prepared) {
      await approveRuntimeUpdate()
      return false
    }
    if (!confirming && !closed) {
      await check(engine)
      if (status[engine]?.ready) error.value = null
    }
    return installed !== false
  } catch (e) {
    report(e)
    return false
  } finally {
    if (!confirming) busy.value = false
  }
}

async function confirm() {
  if (busy.value) return
  document.activeElement?.blur()
  error.value = null
  if (draft.crispasr_local.neg_threshold > draft.crispasr_local.vad_threshold) {
    tab.value = 'vad_asr'
    error.value = {messageKey:'crispasr_invalid_thresholds'}
    await nextTick()
    if (scroller.value) scroller.value.scrollTop = scroller.value.scrollHeight
    return
  }
  busy.value = true
  const attempted = new Set()
  try {
    while (!closed) {
      const checks = await rpc('validate', { settings:probeSettings(), group:'all' })
      if (closed) return
      for (const [group, result] of Object.entries(checks)) {
        invalidate(group)
        status[group] = result
      }
      const missing = ['crispasr', 'llama'].find(key => checks[key]?.ready === false)
        || Object.keys(checks).find(key => !checks[key].ready)
      if (!missing) break
      if (!await promptRepair(missing, attempted)) return
    }
    if (closed) return
    const submit = () => rpc('commit', { settings:clone(draft), baseline, resetPositions:resetPositions.value })
    let result = await submit()
    if (closed && !result.restart) return
    if (result.glossaryError) {
      const answer = await glossaryChoice(result.glossaryError)
      if (closed || !answer) return
      if (answer === 'edit') {
        busy.value = false
        await navigate({glossary:'edit'})
        return
      }
      draft.llama_cpp_local.glossary_path = ''
      result = await submit()
      if (result.glossaryError) throw Error(result.glossaryError)
      if (closed && !result.restart) return
    }
    emit('saved', result)
    if (!result.restart && !result.warning) emit('close')
  } catch (e) { report(e) }
  finally { busy.value = false }
}
provide('editor', {
  t, meta, draft, status, check, invalidate, chooseDownload, openPath, report, resetPositions,
  devices, scanning, refreshDevices, fonts, loadingFonts, ensureFonts,
})

const config = computed(() => session.configStatus)
const reports = computed(() => reportNames(draft.ui_lang))
</script>

<template>
  <div class="editor" @keydown.esc.stop="cancel">
    <div class="workspace" :inert="busy">
      <nav :aria-label="t('settings')">
        <button v-for="[key, icon] in tabs" :key="key" :title="t('tab_'+key)"
                :aria-label="t('tab_'+key)" :aria-current="tab === key ? 'page' : null" @click="tab = key">
          <component :is="icon" :size="17"/><span>{{ t('tab_' + key) }}</span>
        </button>
      </nav>
      <div class="scroll" ref="scroller">
        <div class="content">
          <h2>{{ title }}</h2>
          <p class="muted hint" v-if="firstRun && !meta.repair && tab === 'vad_asr'">{{ t('setup_custom_hint') }}</p>
          <AudioPanel v-if="tab === 'vad_asr'"/>
          <TranslationPanel v-else-if="tab === 'translation'"/>
          <StylePanel v-else-if="tab === 'style'"/>
          <SubtitlePanel v-else-if="tab === 'subtitle'"/>
          <template v-else-if="tab === 'benchmark'">
            <section class="group">
              <button @click="openPath(meta.benchmarkUrl)"><ExternalLink :size="15"/> GitHub · docs/benchmark</button>
              <p class="muted">zh · zh-TW · en · ja</p>
              <div v-for="report in reports" :key="report.file" class="benchmark">
                <h4>{{ report.description }}</h4>
                <code>{{ report.file }}</code>
              </div>
            </section>
          </template>
          <section v-else class="group notes">
            <template v-for="(line,index) in meta.changelog.split(/\r?\n/)" :key="index">
              <h3 v-if="line.startsWith('## ')">{{ line.slice(3) }}</h3>
              <p v-else-if="line && !line.startsWith('# ')">{{ line.replace(/^- /, '• ').replaceAll('**', '') }}</p>
            </template>
          </section>
        </div>
      </div>
    </div>

    <div class="editor-footer">
      <span v-if="error" role="alert"><CircleAlert :size="15"/><span><UiText :message="validationMessage(error)"/></span></span>
      <span v-else-if="busy" class="muted"><LoaderCircle class="spin" :size="17"/></span>
      <span v-else-if="config?.failed" role="alert">{{ t('config_failed') }}</span>
      <span v-else-if="config" class="muted revisions">
        <span>{{ t('config_written') }} <span class="font-mono">#{{ config.written }}</span></span>
        <span v-if="config.acknowledged != null">· {{ t('config_ack') }} <span class="font-mono">#{{ config.acknowledged }}</span></span>
        <span>· {{ t('config_running') }} <span class="font-mono">{{ config.running == null ? '—' : '#' + config.running }}</span></span>
      </span>
      <div class="buttons">
        <button :disabled="busy" @click="cancel">{{ t('local_cancel') }}</button>
        <button class="primary" :disabled="busy" @click="confirm"><Check :size="16"/>{{ t(config?.failed ? 'config_restart' : 'settings_confirm') }}</button>
      </div>
    </div>

    <dialog ref="choiceDialog" aria-labelledby="install-title" @keydown.esc.stop @cancel.prevent="finishChoice(false)">
      <template v-if="choice">
        <h3 id="install-title">{{ t(choice.cuda ? 'cuda_download' : choice.runtime ? 'local_download_update' : 'local_download') }}</h3>
        <p v-if="!choice.runtime && status[choice.group]?.ready"><UiText :message="uiParts('local_replace_model', {filename:selected.filename})"/></p>
        <p v-else-if="choice.info?.message" :style="choice.info.ready ? {} : {color:'var(--danger)'}" role="alert"><UiText :message="validationMessage(choice.info)"/></p>
        <div class="fields">
          <select v-if="choice.runtime" class="wide font-system" v-model="choice.key" @change="copied = false" aria-labelledby="install-title">
            <option v-for="(item,key) in meta.assets[choice.group]" :value="key" :key="key">
              {{ item.filename }} · {{ item.size }}
            </option>
          </select>
          <strong class="wide font-system" v-else-if="!selected.components">{{ selected.filename }} {{ selected.size }}</strong>
          <code class="wide font-ui"><UiText :message="uiParts('local_download_destination',{path:choice.directory})"/></code>
          <template v-if="selected.components">
            <label class="wide" v-for="file in selected.components" :key="file.filename">
              <strong class="font-system">{{ file.filename }} {{ file.size }}</strong>
              <input readonly :value="file.url" :aria-label="file.filename + ' URL'" @click="$event.target.select()">
            </label>
          </template>
          <input v-else class="wide" readonly :value="selected.url" aria-label="URL" @click="$event.target.select()">
          <button @click="copyLink"><Copy :size="15"/>{{ t(copied ? 'local_link_copied' : 'local_copy_link') }}</button>
          <button v-if="choice.runtime" @click="openPath(meta.releases[choice.engine])">
            <ExternalLink :size="15"/>{{ t(choice.engine === 'crispasr' ? 'crispasr_release_page' : 'local_release_page') }}
          </button>
        </div>
        <div class="actions">
          <button @click="finishChoice(false)">{{ t('local_cancel') }}</button>
          <button v-if="choice.runtime" @click="browseInstall"><FolderOpen :size="15"/>{{ t('runtime_install_local') }}</button>
          <button class="primary" @click="finishChoice(true)"><Download :size="15"/>{{ t('local_auto_download') }}</button>
        </div>
      </template>
    </dialog>
  </div>
</template>

<style scoped>
.editor {
  display:flex; flex-direction:column; min-height:0; min-width:0; height:100%; flex:1;
  background:var(--bg); color:var(--text); font-size:13px; line-height:1.45;
}
.workspace { display:flex; flex:1; min-height:0; }
nav { width:172px; flex:none; padding:16px 10px; background:var(--panel); border-right:1px solid var(--border); overflow:auto; }
nav button { justify-content:flex-start; gap:11px; width:100%; background:transparent; color:var(--muted); border:0; border-radius:8px; margin-bottom:3px; min-height:37px; padding:8px 12px; }
nav button span { white-space:normal; text-align:left; text-wrap:balance; }
nav button[aria-current], nav button[aria-current]:hover:not(:disabled) { background:color-mix(in srgb, var(--accent) 12%, transparent); color:var(--accent); font-weight:600; }
nav button:not([aria-current]):hover { background-color:var(--raised); color:var(--text); }
.scroll { flex:1; min-width:0; overflow:auto; scrollbar-gutter:stable; }
.content { max-width:930px; margin:auto; padding:20px clamp(13px, 3vw, 32px) 28px; }
h2 { font-size:21px; font-weight:620; line-height:1.25; letter-spacing:-.02em; margin:0 0 16px; }
.editor-footer { display:flex; flex:none; gap:14px; align-items:center; padding:12px 20px; border-top:1px solid var(--border); background:var(--panel); }
.editor-footer > span { display:flex; gap:6px; align-items:center; min-width:0; max-height:64px; overflow:auto; }
.revisions { flex-wrap:wrap; font-size:12px; font-variant-numeric:tabular-nums; }
.buttons { display:flex; gap:9px; margin-left:auto; }
.buttons button { min-width:82px; min-height:34px; }
.editor :deep(.group) { background:var(--panel); border:1px solid var(--border); padding:17px 19px 18px; margin-bottom:14px; border-radius:12px; }
.editor :deep(h3) { margin:0 0 14px; font-size:15px; font-weight:620; display:flex; gap:10px; align-items:center; justify-content:space-between; }
.editor :deep(h4) { margin:18px 0 10px; font-size:13px; }
.editor :deep(button) { display:inline-flex; gap:6px; align-items:center; white-space:nowrap; }
.editor :deep(svg) { flex:none; }
.editor :deep(.fields) { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:15px 20px; align-items:start; }
.editor :deep(.wide) { grid-column:1/-1; }
.editor :deep(.fields > *), .editor :deep(label) { min-width:0; overflow-wrap:anywhere; }
.editor :deep(.fields label:not(.check)) { display:grid; gap:6px; }
.editor :deep(.check) { display:flex; gap:8px; align-items:center; align-self:center; min-height:29px; cursor:pointer; }
.editor :deep(input:not([type="color"]):not([type="checkbox"]):not([type="radio"])), .editor :deep(select), .editor :deep(textarea) { width:100%; min-width:0; }
.editor :deep(input[type="checkbox"]), .editor :deep(input[type="radio"]) { width:15px; height:15px; margin:0; flex:none; cursor:pointer; }
.editor :deep(input) { accent-color:var(--accent); }
.editor :deep(textarea) { resize:vertical; line-height:1.5; }
.editor :deep(code), .editor :deep([role=alert]) { overflow-wrap:anywhere; }
.editor :deep([role=alert]) { color:var(--danger); font-size:12px; }
.editor :deep(.path-row), .editor :deep(.range) { display:flex; gap:7px; align-items:center; }
.editor :deep(.path-row input), .editor :deep(.path-row select), .editor :deep(.range input) { flex:1; width:0; }
.editor :deep(.range) { min-height:31px; }
.editor :deep(.range output) { min-width:40px; text-align:right; font-variant-numeric:tabular-nums; }
.editor :deep(.actions) { display:flex; gap:8px; flex-wrap:wrap; align-items:center; justify-content:flex-end; margin-top:16px; }
.editor :deep(details) { border-top:1px solid var(--border); }
.editor :deep(summary) { cursor:pointer; padding:12px 0 0; font-weight:500; }
.editor :deep(details[open] summary) { margin-bottom:12px; }
.editor :deep(dialog) {
  color:var(--text); background:var(--panel); border:1px solid var(--border); padding:22px;
  max-width:min(94vw,680px); max-height:94vh; margin:auto; border-radius:14px;
  overflow:auto; box-shadow:0 18px 80px #0006; white-space:normal;
}
.editor :deep(dialog::backdrop) { background:#050a126e; }
.editor :deep(dialog:not([open])) { display:none; }
.editor > dialog { width:min(94vw,570px); }
.hint, .editor > dialog p { margin-bottom:14px; }
.benchmark { border-top:1px solid var(--border); margin-top:14px; }
.benchmark code { color:var(--muted); user-select:text; }
.benchmark h4 { line-height:1.65; font-weight:500; }
.notes p { line-height:1.7; user-select:text; overflow-wrap:anywhere; }
.notes h3 { color:var(--accent); }
.notes h3:not(:first-child) { margin-top:24px; }
.spin { animation:spin 1s infinite linear; }
@keyframes spin { to { transform: rotate(360deg); } }
@media (min-width:801px) {
  nav:lang(ja) { width:216px; }
}
@media (max-width:800px) {
  nav { width:130px; padding-inline:7px; }
  nav button { padding:7px; gap:7px; white-space:normal; text-align:left; }
  .content { padding:16px 12px; }
  .editor :deep(.group) { padding:14px; }
}
@media (max-width:660px) {
  nav { width:51px; }
  nav button { justify-content:center; }
  nav span { display:none; }
  .editor :deep(.fields) { gap:12px; }
  .editor :deep(.path-row) { flex-wrap:wrap; }
  .editor :deep(.path-row input), .editor :deep(.path-row select) { min-width:120px; }
}
@media (max-width:500px) {
  .editor :deep(.fields) { grid-template-columns:minmax(0,1fr); }
  .editor-footer { padding:10px; gap:8px; flex-wrap:wrap; }
}
</style>
