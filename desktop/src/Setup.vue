<script setup>
import { ref } from 'vue'
import { AudioLines, ArrowRight, SlidersHorizontal, Cpu, LoaderCircle } from '@lucide/vue'
import { rpc, quit, notify, t, transfer, apply, ask, uiParts } from './bridge.js'
import UiText from './UiText.vue'
const emit=defineEmits(['custom'])
const detecting=ref(false)
const gpu=ref(null)
const mode=ref(null)
const parallel=ref(4)
async function detect() {
  detecting.value=true
  try {
    const hw=await rpc('detect')
    if (hw.unsupported) {
      await ask(uiParts('setup_cuda_unsupported',{version:hw.cuda}),[[true,t('local_close')]])
      return quit()
    }
    mode.value=null
    parallel.value=4
    gpu.value=hw
  } catch(e) {
    notify(uiParts('setup_detect_failed',{error:e.message}))
    emit('custom')
  } finally { detecting.value=false }
}
async function install() {
  try { await apply(await transfer('install',{mode:mode.value,parallel:parallel.value})) }
  catch(e) { notify(uiParts('local_download_failed',{error:e.message})) }
}
</script>
<template>
<main class="start">
  <section>
    <header><AudioLines :size="23"/>LiveTranslate</header>
    <h1>{{ gpu ? t('setup_quick') : t('setup_title') }}</h1>
    <template v-if="!gpu">
      <p>{{ detecting ? t('setup_detect_gpu') : t('setup_mode_hint') }}</p>
      <div class="routes">
        <button :disabled="detecting" @click="detect" class="primary"><Cpu v-if="!detecting"/><LoaderCircle v-else/>{{ t('setup_quick') }} <ArrowRight/></button>
        <button :disabled="detecting" @click="$emit('custom')"><SlidersHorizontal/>{{ t('setup_custom') }} <ArrowRight/></button>
      </div>
    </template>
    <template v-else>
      <p><UiText :message="uiParts(gpu.cuda?'setup_download_start':'setup_vulkan_download_start',{...gpu,version:gpu.cuda})"/></p>
      <p v-if="gpu.cudaWarning"><UiText :message="uiParts('setup_cuda_warning',{version:gpu.cuda})"/></p>
      <fieldset>
        <legend>{{ t('setup_asr_mode') }}</legend>
        <label v-for="item in ['japanese','multilingual']" :key="item">
          <input type="radio" name="asr-mode" v-model="mode" :value="item"/>
          {{ t('setup_'+item) }}
        </label>
      </fieldset>
      <label class="parallel">{{ t('setup_parallel') }}
        <select v-model.number="parallel" name="parallel">
          <option v-for="count in (gpu.cuda ? 7 : 6)" :key="count" :value="count">{{ count }}</option>
        </select>
      </label>
      <div class="actions"><button @click="gpu=null">{{ t('local_cancel') }}</button><button class="primary" :disabled="!mode" @click="install"><ArrowRight :size="17"/>{{ t('local_download') }}</button></div>
    </template>
  </section>
</main>
</template>
<style scoped>
.start { height:100%; display:grid; place-items:center; background:radial-gradient(ellipse at top right,#12363260,transparent 58%),var(--bg); padding:35px; overflow:auto }
.parallel { display:flex; align-items:center; gap:12px }
.parallel select { width:82px }
fieldset { border:0; padding:0; display:grid; gap:10px }
legend { margin-bottom:12px; font-weight:600 }
label { display:flex; align-items:center; gap:10px; cursor:pointer }
input[type=radio] { width:16px; height:16px; accent-color:var(--accent) }
section { width:min(590px,100%); display:grid; gap:21px }
header { display:flex; gap:9px; align-items:center; font-weight:600; color:var(--accent); font-size:16px }
h1 { font-size:35px; font-weight:600; letter-spacing:-.035em; line-height:1.1 }
p { color:var(--muted); font-size:15px; line-height:1.7 }
.routes { display:grid; grid-template-columns:1fr 1fr; gap:18px; margin-top:10px }
.routes button { padding:21px; font-size:16px; gap:12px; border-radius:10px }
.routes button :last-child { margin-left:auto; width:18px }
</style>
