import { emitTo } from '@tauri-apps/api/event'
import { computed, ref, watch } from 'vue'
import { assetTarget } from './settings/fields.js'
import { win, settings as s, native, rpc, t, uiParts, validationMessage, patch, ask, show, download, apply, notify } from './bridge.js'

const local = 'llama_cpp_local'
const api = 'openai_compatible'
const choices = () => [[false,t('local_cancel')],[true,t('settings_confirm')]]
const confirmSwitch = name => ask(uiParts('switch_model',{name}),choices())

export function useQuick(meta) {
  const busy=ref(false)
  const model = computed(()=> s.value.translation_backend === local
    ? s.value[local].model : 'api-'+s.value.active_model)
  const targetList = computed(()=>{
    const current = s.value.translation_backend === local
      ? s.value[local] : s.value.models[s.value.active_model]
    const plamo = current?.prompt_profile === 'plamo3' || current?.model?.toLowerCase().includes('plamo')
    return plamo ? meta.plamoTargets : meta.targets
  })
  const lists = computed(()=>({
    ui:meta.uiLanguages,
    source:meta.sources.map(([key,name])=>[key,name || t('asr_lang_auto')]),
    target:targetList.value,
    asr:meta.asrModels.map(m=>[m,m]),
    translation:[...meta.translationModels.map(m=>[m,m]),
      ...s.value.models.map((m,i)=>['api-'+i,'API · '+(m.name||m.model)])]
  }))
  const selected = computed(()=>({
    ui:s.value.ui_lang, source:s.value.asr_language, target:s.value.target_language,
    asr:s.value.crispasr_local.asr_model, translation:model.value
  }))
  // Only committed settings drive the tray. Native checkmarks occupy the
  // Windows menu gutter and never become part of the displayed names.
  const trayChoices = computed(()=>JSON.stringify({
    subtitle: Boolean(s.value.subtitle_mode.enabled),
    choices: Object.fromEntries(Object.entries(lists.value).map(([key,items])=>
      [key, items.map(([val,label])=>[val, label, selected.value[key]===val])]))
  }))
  // Serialize asynchronous native rebuilds so an older selection cannot
  // finish after a newer commit.
  let trayUpdate = Promise.resolve()
  watch(trayChoices, text=>{
    trayUpdate = trayUpdate.then(()=>native('tray_choices',JSON.parse(text))).catch(notify)
  },{immediate:true})

  async function source(language) {
    const result = await rpc('source',{language,confirm:!editorOpen.value})
    const name=result.needsDownload || result.needsConfirm
    if (!name) return apply(result)
    if (result.needsDownload) {
      await win.show()
      const options=[[false,t('local_cancel')]]
      if (name===meta.haasModel) options.push(['dismiss',t('dismiss_reminder')])
      options.push([true,t('local_download')])
      const answer=await ask(uiParts('download_model',{name}),options)
      if (answer==='dismiss') return apply(await rpc('source',{language,dismiss:true}))
      if (!answer || !await download('asr',name,result.directory)) return
    }
    // Normal language changes follow the configured model automatically.
    // Explicitly protect any unsaved edits before a managed restart.
    if (editorOpen.value && !await confirmSwitch(name)) return
    await apply(await rpc('source',{language,confirm:true}))
  }

  async function changeModel(key,value) {
    const index = value.startsWith('api-') ? Number(value.slice(4)) : null
    if (index !== null && s.value.translation_backend === api) return patch({active_model:index})
    const name = index === null ? value : s.value.models[index].name
    if (editorOpen.value && !await confirmSwitch(name)) return
    const next = JSON.parse(JSON.stringify(s.value))
    let changes
    if (key === 'asr') {
      next.crispasr_local.asr_model = value
      changes={crispasr_local:{asr_model:value}}
    } else if (index===null) {
      next.translation_backend=local
      next[local].model=value
      changes={translation_backend:local,[local]:{model:value}}
    } else {
      next.translation_backend=api
      changes={translation_backend:api,active_model:index}
    }
    const status = await rpc('validate',{settings:next,group:'all'})
    for (const [group,item] of Object.entries(status)) {
      if (item.ready) continue
      const [path, model] = assetTarget(next, group) || []
      if (!model) { notify(validationMessage(item.repair ? item.cuda : item)); return show('settings') }
      await win.show()
      if (!await ask(validationMessage(item),[[false,t('local_cancel')],[true,t('local_download')]])) return
      if (!await download(group,model,path?.trim() || meta.folders[group])) return
    }
    await patch(changes)
  }

  const editorOpen = ref(false)
  let pendingIntent
  function sendIntent() {
    if (editorOpen.value && pendingIntent) {
      emitTo('settings','editor-intent',pendingIntent)
      pendingIntent=null
    }
  }
  win.listen('editor-visibility',e=>{editorOpen.value=e.payload; sendIntent()})
  async function openEditor(intent) {
    pendingIntent=intent
    await show('settings')
    sendIntent()
  }
  async function select(key,value) {
    if(key==='ui' && lists.value.ui.some(([v])=>v===value)) return openEditor({language:value})
    if (busy.value || selected.value[key]===value || !lists.value[key]?.some(([v])=>v===value)) return
    busy.value=true
    try {
      if (key==='source') await source(value)
      else if (key==='target') await patch({target_language:value})
      else await changeModel(key,value)
    } finally { busy.value=false }
  }
  function choose(key,e) {
    const value=e.target.value
    e.target.value=selected.value[key]
    return select(key,value)
  }
  return {busy,lists,selected,choose,select,openEditor}
}
