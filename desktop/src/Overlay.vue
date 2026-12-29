<script setup>
import { computed, ref, reactive, shallowReactive, onMounted, watch, nextTick } from 'vue'
import { AudioLines, Captions, ArrowRight, Pin, ChevronUp, ChevronDown, Settings2, Ellipsis,
  RotateCw, Minus, X, Check, Trash2, Copy, ArrowDownToLine, Terminal, BookOpen, MousePointer2, PanelsTopLeft } from '@lucide/vue'
import { win, settings as s, native, rpc, on, t, uiParts, patch, show, quit, session, notify, ask, modal, progress, glossaryChoice, savePosition, apply } from './bridge.js'
import { updateRow } from './display.js'
import { rgba } from '../../livetranslate/resources/obs/caption.mjs'
import { restore, resize, observe } from './geometry.js'
import { useQuick } from './quick.js'
import Monitor from './Monitor.vue'
import LogView from './LogView.vue'
const {meta}=defineProps({meta:Object})
const {busy,lists,selected,choose,select,openEditor}=useQuick(meta)
const menu=ref(false), logsOpen=ref(false), compact=ref(false)
const entries=reactive([]), logs=shallowReactive([]), scroller=ref()
const context=ref(null)
const options=reactive({pin:session.overlay.topmost,scroll:session.overlay.auto_scroll,through:false,taskbar:session.overlay.taskbar})
const sub=computed(()=>s.value.subtitle_mode)
const style=computed(()=>s.value.style)
const light=computed(()=>{
  const rgb=style.value.header_color.match(/[a-f0-9]{2}/gi)?.map(v=>parseInt(v,16)) || []
  return (rgb[0]*.3+rgb[1]*.6+rgb[2]*.1)>155
})
const panel=computed(()=>({
  '--back':rgba(style.value.bg_color,style.value.bg_opacity),
  '--header':rgba(style.value.header_color,style.value.header_opacity),
  '--stamp':style.value.timestamp_color,
  '--original':style.value.original_color,'--translated':style.value.translation_color,
  '--origfont':style.value.original_font_family,'--tlfont':style.value.translation_font_family,
  '--origsize':style.value.original_font_size+'pt','--tlsize':style.value.translation_font_size+'pt',
  borderRadius:style.value.border_radius+'px',opacity:style.value.window_opacity/100
}))
const trayKeys={
  ui:'tray_menu_ui_lang',settings:'settings',logs:'window_log',subtitle:'subwin_show',glossary:'tray_glossary',restart:'restart',quit:'quit',
  source:'tray_menu_asr_lang',target:'tray_menu_target_lang',asr:'tray_menu_asr_model',models:'tray_menu_translation_model',
}
const labels={...trayKeys,clear:'clear_list',through:'click_through',scroll:'auto_scroll',taskbar:'taskbar',subthrough:'subwin_click_through_tray'}
const checked = key => key==='subthrough'?sub.value.click_through:options[key]
const trayLabels = computed(()=>JSON.stringify(Object.fromEntries(Object.entries(trayKeys).map(([key,value])=>[key,t(value)]))))
watch(trayLabels,text=>native('tray_labels',{labels:JSON.parse(text)}).catch(notify),{immediate:true})
const actions = [
  ['through',MousePointer2],['scroll',ArrowDownToLine],['taskbar',PanelsTopLeft],['subthrough',Captions],
  ['glossary',BookOpen],['logs',Terminal],['clear',Trash2]
]
function follow() {
  if (!options.scroll) return
  nextTick(()=>{ if (scroller.value) scroller.value.scrollTop=scroller.value.scrollHeight })
}
let seq=0
on('log', entry=>{logs.push({...entry,n:seq++}); if(logs.length>2000) logs.splice(0,100)})
on('clear',()=>{entries.length=0})
// Keep device failures visible even if the overlay was hidden or click-through.
const failures = new Map()
let showingFailure = false
async function deviceAlert() {
  if (showingFailure || !failures.size || modal.value || progress.value) return
  showingFailure = true
  const [device, text] = failures.entries().next().value
  failures.delete(device)
  try {
    const dismissed = ask(text, [[true,t('local_close')]])
    await openEditor({device})
    await dismissed
  } catch (error) { notify(error) }
  finally {
    showingFailure = false
    showFailure()
  }
}
on('deviceError', ({device,text}) => {
  failures.set(device, text)
  deviceAlert()
})
let pendingGlossary = ''
async function showFailure() {
  if (showingFailure || modal.value || progress.value) return
  if (failures.size) return deviceAlert()
  if (!pendingGlossary) return
  const error = pendingGlossary
  pendingGlossary = ''
  try {
    const answer = await glossaryChoice(error)
    if (answer === 'edit') await openEditor({glossary:'edit'})
    if (answer === 'disable') await apply(await rpc('disableGlossary'))
  } catch (e) { notify(e) }
}
on('glossaryError', ({error}) => {
  pendingGlossary = error
  showFailure()
})
watch([modal,progress],showFailure)
let reportedFailure = false
on('configStatus', state => {
  if (state.failed && !reportedFailure) {
    reportedFailure = true
    show('settings').catch(notify)
  }
})
for(const event of ['message','translation','diagnostics']) on(event,data=>{
  if(updateRow(entries,event,data,session.overlay.max_messages)) follow()
})
function contextMenu(e,row) {
  menu.value=false
  context.value={row,left:Math.min(e.clientX,innerWidth-210),top:Math.min(e.clientY,innerHeight-126)}
}
async function copy(mode) {
  const r=context.value.row
  context.value=null
  await navigator.clipboard.writeText((mode==='original'?[r.text]:mode==='translation'?[r.translated]:[r.text,r.translated]).filter(Boolean).join('\n'))
}
let lastH
async function toggleSize() {
  if (!compact.value) lastH=innerHeight
  compact.value=!compact.value
  await resize(innerWidth, compact.value?260:lastH||500)
  follow()
}
async function action(key) {
  menu.value=false
  context.value=null
  if (key.includes(':')) {
    const i=key.indexOf(':')
    return select(key.slice(0,i),key.slice(i+1))
  }
  if (key==='settings') return openEditor(null)
  if (key==='restart') return native('restart_app')
  if (key==='quit') return quit()
  if (key==='hide') return win.hide()
  if (key==='show') { options.through=false; return syncThrough() }
  if (key==='clear') return rpc('clear')
  if (key==='logs') {
    await win.show()
    await win.unminimize()
    if(options.through) await action('show')
    logsOpen.value=!logsOpen.value
    return follow()
  }
  if (key==='glossary') return openEditor({glossary:true})
  if (key==='close-subtitle') return patch({subtitle_mode:{enabled:false}})
  if (key==='subtitle') return patch({subtitle_mode:{enabled:!sub.value.enabled}})
  if (key==='subthrough') return patch({subtitle_mode:{click_through:!sub.value.click_through}})
  if (Object.hasOwn(options,key)) {
    const enabled=!options[key]
    if (key==='pin') await win.setAlwaysOnTop(enabled)
    if (key==='through' && enabled) notify(uiParts('through_hint'),3500)
    if (key==='taskbar') await win.setSkipTaskbar(!enabled)
    options[key]=enabled
    if(key==='scroll') follow()
  }
}
function place() {
  return restore(s.value.overlay_x,s.value.overlay_y,s.value.overlay_w||session.overlay.width,
    s.value.overlay_h||session.overlay.height,'main')
}
watch(()=>sub.value.enabled, enabled=>{ if(enabled) show('subtitle') })
watch(()=>s.value.overlay_x, (x,old)=>{if (x==null && old!=null) place()})
const header=ref()
function syncThrough() {
  const enabled=Boolean(options.through && !menu.value && !modal.value && !progress.value)
  return native('overlay_through',{enabled,header:header.value?.offsetHeight||40})
}
watch([()=>options.through,menu,()=>!!modal.value,()=>!!progress.value],syncThrough)
on('native',key=>action(key).catch(notify))
onMounted(async()=>{
  window.addEventListener('keydown',e=>{
    if (e.key==='Escape') { menu.value=false; context.value=null; logsOpen.value=false }
    if(e.ctrlKey && e.key===',') show('settings')
  })
  const start=rpc('ready').catch(notify)
  new ResizeObserver(()=>{ if(options.through) syncThrough() }).observe(header.value)
  window.addEventListener('resize',follow)
  try {
    await place()
    await observe(({x,y,width,height})=>savePosition({overlay_x:x,overlay_y:y,overlay_w:width,overlay_h:compact.value?lastH:height}))
    await win.listen('position',({payload:{x,y}})=>savePosition({subtitle_mode:{window_x:x,window_y:y}}))
    if(sub.value.enabled) await show('subtitle')
  } finally { await start }
})
</script>

<template>
<main class="overlay" :style="panel" :class="{light,compact}" @pointerdown="menu=false;context=null" @contextmenu.prevent>
  <header ref="header">
    <div class="top">
      <div class="brand" data-tauri-drag-region @dblclick="toggleSize"><AudioLines :size="19"/>LiveTranslate</div>
      <button class="ico opt" :title="t('top_most')" :aria-pressed="options.pin" @click="action('pin')"><Pin :size="15"/></button>
      <button class="ico" :title="t('subwin_show')" :aria-pressed="sub.enabled" @click="action('subtitle')"><Captions :size="18"/></button>
      <button class="ico" :title="t(compact?'mode_full':'mode_compact')" @click="toggleSize"><ChevronDown v-if="compact"/><ChevronUp v-else/></button>
      <button class="ico" :title="t('settings')" @click="action('settings')"><Settings2/></button>
      <button class="ico" :title="t('tray_menu_overlay')" @pointerdown.stop @click="menu=!menu;context=null"><Ellipsis/></button>
      <div class="divider"></div>
      <button class="ico" :title="t('restart')" :aria-label="t('restart')" @click="action('restart').catch(notify)"><RotateCw/></button>
      <button class="ico" :title="t('hide')" @click="action('hide')"><Minus/></button>
      <button class="ico exit" :title="t('quit')" @click="action('quit')"><X/></button>
    </div>
    <div v-if="!compact && !logsOpen" class="selection">
      <template v-for="(key,i) in ['source','target','asr','translation']" :key="key">
        <label :class="{model:i>1}"><span v-if="i>1">{{ i===2?'ASR':'MT' }}</span>
          <select :class="{'font-system':i>1}" :aria-label="t(labels[key==='translation'?'models':key])" :title="selected[key]" :disabled="busy"
             :value="selected[key]" @change="choose(key,$event)">
            <option v-for="[value,name] in lists[key]" :key="value" :value="value">{{name}}</option>
          </select>
        </label>
        <ArrowRight v-if="i===0" class="arrow" :size="15"/>
        <div v-if="i===2"></div>
      </template>
    </div>
  </header>
  <LogView v-if="logsOpen" :logs="logs" @close="action('logs')" @clear="logs.length=0"/>
  <div v-show="!logsOpen" class="output">
    <div ref="scroller" class="stream" aria-live="polite">
      <div v-if="!entries.length" class="empty"><AudioLines :size="32"/><p>{{t('waiting_audio')}}</p></div>
      <article v-for="r in entries" :key="r.id" @contextmenu.prevent.stop="contextMenu($event,r)">
        <div v-if="!compact" class="meta"><time class="font-mono">{{r.time}}</time><b class="font-mono">{{r.language}}</b>
          <span>ASR <span class="font-mono">{{Math.round(r.asrMs)}}</span> ms</span><span v-if="r.ms>0">TL <span class="font-mono">{{Math.round(r.ms)}}</span> ms</span>
          <button class="ico" :title="t('copy_all')" @click="contextMenu($event,r)"><Copy :size="13"/></button>
        </div>
        <p class="orig" dir="auto">{{r.text}}</p>
        <p class="tl" v-if="r.translated" dir="auto">{{r.translated}}</p>
        <small v-else-if="r.translated===null && !r.error" class="muted">{{t('translating')}}</small>
        <p class="err font-system" v-if="r.error">{{ r.error }}</p>
      </article>
    </div>
    <Monitor v-show="!compact" :vad-model="s.crispasr_local.vad_model">
      <button class="ico" :title="t('clear_list')" @click="action('clear')"><Trash2 :size="14"/></button>
    </Monitor>
  </div>
  <aside v-if="menu" class="popup" @pointerdown.stop>
    <button v-for="[key,Icon] in actions" :key="key" @click="action(key)"><component :is="Icon" :size="15"/>{{ t(labels[key]||key) }}<Check v-if="checked(key)" :size="15"/></button>
  </aside>
  <aside v-if="context" class="popup copy" @pointerdown.stop :style="{top:context.top+'px',left:context.left+'px'}">
    <button v-for="mode in ['original','translation','all']" :key="mode" @click="copy(mode)">{{ t('copy_'+mode) }}</button>
  </aside>
</main>
</template>

<style scoped>
.overlay { --edge:#8898ae30; height:100%; display:flex; flex-direction:column; overflow:hidden; position:relative; background:var(--back); border:1px solid var(--edge) }
.light { --text:#192334; --muted:#465468; --accent:#08765f; --raised:#e1e8f3; --panel:#f1f5fc; --bg:#fcfdff; color:var(--text); color-scheme:light }
header { background:var(--header); border-bottom:1px solid var(--edge) }
.top,.brand,.meta { display:flex; align-items:center }
.top { padding:4px 7px 4px 13px; gap:1px }
.brand { flex:1; gap:8px; font-weight:650; height:31px; cursor:move; font-size:13px }
.brand svg,.arrow { color:var(--accent); pointer-events:none }
.ico { width:30px; height:28px; padding:0; color:var(--muted); background:none; border:none }
.ico svg:not([size]) { max-width:16px }
.ico:hover { background:#838faa30!important; color:var(--text) }
.ico[aria-pressed=true] { color:var(--accent); background:#48ddbd15 }
.exit:hover { background:#b4354e!important; color:white }
.divider { width:1px; margin:0 5px; height:15px; background:var(--edge) }
.selection { display:grid; grid-template-columns:minmax(0,1fr) 16px minmax(0,1fr); column-gap:7px; row-gap:5px; padding:2px 14px 8px; align-items:center }
.selection label { display:flex; align-items:center; gap:6px; min-width:0; padding:0 6px; border:1px solid var(--edge); border-radius:6px; background:#8ba2ce10 }
.selection select { width:100%; font-size:13px; font-weight:600; background:transparent; padding:5px 3px; height:30px; border:0 }
.selection .model { background:none; border-color:transparent }
.selection .model select { font-weight:400; color:var(--muted); font-size:12px; padding:0; height:22px }
.selection label span { font-size:11px; color:var(--muted) }
.output { display:flex; flex-direction:column; flex:1; min-height:0 }
.stream { flex:1; min-height:0; padding:2px 16px; overflow:auto; user-select:text }
.empty { height:100%; display:flex; flex-direction:column; gap:10px; align-items:center; justify-content:center; color:var(--stamp); font-size:13px }
article { padding:10px 0 12px; overflow-wrap:anywhere }
article+article { border-top:1px solid var(--edge) }
.compact article { padding:5px 0 }
.meta { color:var(--stamp); font-size:11px; line-height:1.4; gap:12px; margin-bottom:2px; height:19px }
.meta .ico { margin-left:auto; opacity:0 }
article:hover .ico,.meta .ico:focus { opacity:1 }
.meta b { color:var(--accent); font-weight:500; text-transform:uppercase }
.orig,.tl,.err { white-space:pre-wrap; line-height:1.45 }
.orig { color:var(--original); font-family:var(--origfont),sans-serif; font-size:var(--origsize) }
.tl { color:var(--translated); font-family:var(--tlfont),sans-serif; font-size:var(--tlsize); margin-top:2px }
.err { color:var(--danger); font-size:12px }
.popup { position:absolute; right:9px; top:37px; max-height:calc(100% - 46px); overflow:auto; display:grid; background:var(--panel); border:1px solid var(--border); color:var(--text); border-radius:9px; padding:5px; box-shadow:0 8px 24px #0007; min-width:210px }
.popup.copy { width:200px; min-width:0; right:auto }
.popup button { justify-content:flex-start; border:none; gap:9px; padding:7px 10px; background:transparent; font-weight:400 }
.popup button:hover { background:#95a2b522 }
.popup button svg:nth-of-type(2) { margin-left:auto; color:var(--accent) }
@media (max-height:325px) {
  .overlay:not(.compact) .selection {padding-bottom:3px;row-gap:2px}
  article {padding:5px 0}
  .meta {height:16px}
}
@media (max-width:420px) { .top {gap:0}.ico{width:27px}.selection {column-gap:4px; padding-inline:9px} }
</style>
