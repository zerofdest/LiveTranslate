<script setup>
import { ref, shallowRef, onMounted, watch, defineAsyncComponent, nextTick } from 'vue'
import { emitTo } from '@tauri-apps/api/event'
import { AudioLines, X } from '@lucide/vue'
import { win, view, session, bootstrap, settings, connect, rpc, t, on, quit, notify, notice,
  progress, cancelTransfer, modal, apply, savePosition } from './bridge.js'
import { observe, restore } from './geometry.js'
import UiText from './UiText.vue'

const Overlay = defineAsyncComponent(() => import('./Overlay.vue'))
const Settings = defineAsyncComponent(() => import('./Settings.vue'))
const Subtitle = defineAsyncComponent(() => import('./Subtitle.vue'))
const Setup = defineAsyncComponent(() => import('./Setup.vue'))
const visible = ref(true)
const custom = ref(false)
const loading = ref(true)
const failure = ref('')
const meta = shallowRef()
const editor=ref()
async function editorReady() {
  if (view!=='settings') return
  await nextTick()
  await emitTo('main','editor-visibility',true)
}
if(view==='settings') watch(visible, v => {
  if (!v) emitTo('main','editor-visibility',false)
})
watch(settings, s => {
  const family = s?.ui_font_family
  // Treat the selected value as one font family, not as an arbitrary CSS list.
  document.documentElement.style.setProperty('--ui',
    family ? CSS.escape(family) + ', var(--font-system)' : '')
}, { immediate:true })

async function saved(result) {
  if (!visible.value && result.restart) return quit()
  await apply(result)
  if (result.warning && !result.restart) closeEditor()
}
function closeEditor() {
  if (meta.value?.repair) return quit()
  if (session.firstRun) { custom.value=false; return }
  visible.value = false
  win.hide()
}
async function hideEditor() {
  visible.value = false
  if (progress.value) await cancelTransfer()
  modal.value?.done(null)
}
async function hiddenAction(action) {
  if (action === 'close-settings') await hideEditor()
  if (action === 'open-settings' && !visible.value) {
    meta.value = await bootstrap()
    visible.value = true
  }
}
function escape() {
  if (modal.value) modal.value.done(null)
  else if (progress.value) cancelTransfer()
}
onMounted(async () => {
  try {
    await connect()
    if (view !== 'subtitle') meta.value = await bootstrap()
    if (view === 'settings') {
      on('native',hiddenAction)
      await win.listen('editor-intent',({payload})=>editor.value?.navigate(payload))
      const s=settings.value
      await win.setTitle(t('window_control_panel'))
      await restore(s.panel_x,s.panel_y,1040,s.panel_h || 740,'settings')
      await observe(({x,y,height}) => savePosition({panel_x:x,panel_y:y,panel_h:height}))
    } else if (session.firstRun) {
      custom.value = !!meta.value.repair
      await win.setTitle(t(custom.value ? 'window_control_panel' : 'window_setup'))
      await restore(null,null,1040,740,'settings')
    }
    loading.value = false
  } catch(e) { failure.value = String(e) }
  window.addEventListener('keydown', e => { if (e.key === 'Escape') escape() })
})
</script>

<template>
  <div v-if="failure" class="mask"><div class="dialog"><b>LiveTranslate</b><p class="font-system">{{ failure }}</p>
    <button @click="quit">Exit</button></div></div>
  <div v-else-if="loading && view !== 'subtitle'" class="opening"><AudioLines/>LiveTranslate</div>
  <template v-else-if="!loading">
    <Subtitle v-if="view === 'subtitle'"/>
    <Setup v-else-if="session.firstRun && !custom" @custom="custom=true"/>
    <Settings v-else-if="visible && (view === 'settings' || session.firstRun)"
      ref="editor" @ready="editorReady" :meta="meta" :settings="settings" :first-run="session.firstRun"
      @close="closeEditor" @saved="saved"/>
    <Overlay v-else-if="view === 'main'" :meta="meta"/>
  </template>
  <div v-if="progress" class="mask">
    <section class="dialog" role="dialog" aria-modal="true">
      <p class="font-system">{{ progress.title }}</p><progress :value="progress.percent < 0 ? undefined : progress.percent" max="100"/>
      <div class="actions"><span style="margin-right:auto">{{ t(progress.cancelling ? 'local_cancelling' : progress.installing ? 'local_installing' : progress.verifying ? 'runtime_verifying' : 'local_downloading') }}
        <span class="font-mono">{{ progress.percent >= 0 ? progress.percent + '%' : '' }}</span></span>
        <button :disabled="progress.cancelling" @click="cancelTransfer">{{ t('local_cancel') }}</button></div>
    </section>
  </div>
  <div v-if="modal" class="mask" @click.self="modal.done(null)">
    <section class="dialog" role="dialog" aria-modal="true">
      <b>LiveTranslate</b><p><UiText :message="modal.message"/></p>
      <div class="actions"><button v-for="([key,label],i) in modal.choices" :key="i" :class="{primary:i===modal.choices.length-1}" @click="modal.done(key)">{{ label }}</button></div>
    </section>
  </div>
  <div v-if="notice && view!=='subtitle'" class="toast" role="alert" @click="notice=''"><UiText :message="notice"/> <X :size="13"/></div>
</template>
<style scoped>
.opening { background:var(--bg); color:var(--accent); display:flex; gap:10px; align-items:center; justify-content:center; height:100%; font-size:16px }
</style>
