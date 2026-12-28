<script setup>
import { computed, inject, watch } from 'vue'
import { Download, RefreshCw } from '@lucide/vue'
import AssetPath from './AssetPath.vue'
import AssetProbe from './AssetProbe.vue'
import FontPicker from './FontPicker.vue'
import NumberInput from './NumberInput.vue'
import { maxInterval } from './fields.js'

const { t, draft, meta, devices, refreshDevices, scanning, check, chooseDownload } = inject('editor')
const asr = draft.crispasr_local
watch(() => asr.asr_model, () => check('asr'))
const timing = meta.asrTiming
const intervalStep = timing.periodicIntervalStepMs
const mode = computed(() => asr.periodic_asr ? asr.periodic_asr_parameters : asr)
const limit = computed(() => maxInterval(asr.periodic_asr_parameters.max_speech, intervalStep))
watch(limit, max => {
  const periodic = asr.periodic_asr_parameters
  periodic.periodic_interval_ms = Math.min(periodic.periodic_interval_ms, max)
}, { flush: 'sync' })
function withSaved(list, saved, special) {
  return saved && saved !== special && !list.includes(saved) ? [saved, ...list] : list
}
</script>

<template>
  <section class="group">
    <h3>{{ t('group_asr_input') }}
      <button class="ghost" :disabled="scanning" :title="t('label_audio')" :aria-label="t('label_audio')" @click="refreshDevices">
        <RefreshCw :size="15" :class="{spinning:scanning}" />
      </button>
    </h3>
    <div class="fields">
      <label>{{ t('label_audio') }}
        <select id="audio_device" v-model="draft.audio_device" :class="{'font-system':draft.audio_device != null && draft.audio_device !== '__disabled__'}">
          <option class="font-ui" :value="null">{{ t('system_default') }}</option>
          <option class="font-ui" value="__disabled__">{{ t('audio_disabled') }}</option>
          <option class="font-system" v-for="device in withSaved(devices.outputs, draft.audio_device, '__disabled__')" :key="device">{{ device }}</option>
        </select>
      </label>
      <label>{{ t('label_mic') }}
        <select id="mic_device" v-model="draft.mic_device" :class="{'font-system':draft.mic_device != null && draft.mic_device !== '__default__'}">
          <option class="font-ui" :value="null">{{ t('mic_disabled') }}</option>
          <option class="font-ui" value="__default__">{{ t('system_default') }}</option>
          <option class="font-system" v-for="device in withSaved(devices.inputs, draft.mic_device, '__default__')" :key="device">{{ device }}</option>
        </select>
      </label>
      <label>{{ t('label_ui_lang') }}
        <select v-model="draft.ui_lang">
          <option v-for="[code, name] in meta.uiLanguages" :key="code" :value="code">{{ name }}</option>
        </select>
      </label>
      <FontPicker :label="t('label_ui_font')" v-model="draft.ui_font_family"/>
    </div>
    <h4>{{ t('label_asr_language_models') }}</h4>
    <div class="fields">
      <label v-for="(models, group) in meta.languageModels" :key="group">{{ t('asr_language_model_' + group) }}
        <select class="font-system" v-model="draft.asr_language_models[group]">
          <option v-for="model in models" :key="model">{{ model }}</option>
        </select>
      </label>
    </div>
  </section>

  <section class="group">
    <h3>{{ t('group_crispasr_local') }}</h3>
    <div class="fields">
      <AssetPath group="crispasr" :label="t('crispasr_path')" />
      <AssetPath group="asr" :label="t('local_model_path')" />
      <div id="asset-asr" class="model-row wide">
        <label for="asr-model">{{ t('crispasr_asr_model') }}</label>
        <div class="path-row">
          <select class="font-system" id="asr-model" v-model="asr.asr_model">
            <option v-for="model in meta.asrModels" :key="model">{{ model }}</option>
          </select>
          <button :aria-label="t('local_download') + ' · ' + t('crispasr_asr_model')" @click="chooseDownload('asr')">
            <Download :size="15"/>{{ t('local_download') }}
          </button>
        </div>
        <AssetProbe group="asr" />
      </div>
      <div id="asset-vad" class="model-row wide">
        <label for="vad-model">{{ t('crispasr_vad_model') }}</label>
        <div class="path-row">
          <input id="vad-model" :value="asr.vad_model" readonly aria-readonly="true" spellcheck="false">
          <button :aria-label="t('local_download') + ' · ' + t('crispasr_vad_model')" @click="chooseDownload('vad')">
            <Download :size="15"/>{{ t('local_download') }}
          </button>
        </div>
        <AssetProbe group="vad" />
      </div>
    </div>
  </section>

  <section class="group">
    <h3>{{ t('crispasr_shared_parameters') }}</h3>
    <div class="fields">
      <label class="check wide"><input type="checkbox" v-model="asr.periodic_asr">{{ t('crispasr_periodic_asr') }}</label>
      <label>{{ t('crispasr_max_speech') }}
        <NumberInput v-model="mode.max_speech" :min="asr.periodic_asr ? timing.periodicMaxSpeechMinS : timing.maxSpeechMinS" :max="3600" :step=".001" unit="s" />
      </label>
      <label v-if="asr.periodic_asr">{{ t('crispasr_periodic_interval') }}
        <NumberInput v-model="mode.periodic_interval_ms" :min="intervalStep" :max="limit" :step="intervalStep" unit="ms" />
        <small class="muted"><span class="font-mono">{{ intervalStep }} – {{ limit }}</span> ms · Δ <span class="font-mono">{{ intervalStep }}</span> ms</small>
      </label>
      <label>--vad-min-silence-duration-ms<NumberInput v-model="mode.vad_min_silence_duration_ms" unit="ms" /></label>
      <label>--vad-min-speech-duration-ms<NumberInput v-model="asr.vad_min_speech_duration_ms" unit="ms" /></label>
      <label>--vad-threshold<NumberInput v-model="asr.vad_threshold" :max="1" :step=".01"/></label>
      <label>--neg_threshold<NumberInput v-model="asr.neg_threshold" :max="1" :step=".01"/></label>
      <div v-if="asr.neg_threshold > asr.vad_threshold" class="wide" role="alert">{{ t('crispasr_invalid_thresholds') }}</div>
    </div>
  </section>
</template>

<style scoped>
.model-row { display:grid; gap:6px; }
.spinning { animation: checking 1s infinite linear; }
@keyframes checking { to { transform: rotate(360deg); } }
</style>
