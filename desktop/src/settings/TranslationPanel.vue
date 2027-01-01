<script setup>
import { computed, inject, ref, watch } from 'vue'
import { ClipboardCopy, FolderOpen, FolderSearch, ExternalLink, RotateCcw } from '@lucide/vue'
import { ask, pick, rpc, session } from '../bridge.js'
import AssetPath from './AssetPath.vue'
import ApiModels from './ApiModels.vue'
import NumberInput from './NumberInput.vue'

const { draft, meta, t, openPath, report, committed, confirm } = inject('editor')
const local = draft.llama_cpp_local
const useLocal = computed(() => draft.translation_backend === 'llama_cpp_local')
const plamo = computed(() => meta.plamoModels.includes(local.model))
const profile = computed(() => !useLocal.value ? 'openai_compatible' : plamo.value ? 'plamo3' : 'hymt3')
const promptTitles = {
  openai_compatible: ['OpenAI', 'group_system_prompt'],
  plamo3: ['PLaMo 3', 'group_plamo_prompt'],
  hymt3: ['Hy-MT3', 'group_hymt_prompt'],
}
const promptPreset = computed(() => Object.keys(meta.promptPresets)
  .find(key => meta.promptPresets[key].trim() === draft.translation_prompts[profile.value].trim()) || 'custom')
const configKey = computed(() => meta.samplingKeys[local.model])
watch(configKey, key => {
  const defaults = plamo.value ? meta.plamoOptions : meta.hyOptions
  local.model_options[key] = { ...defaults, ...local.model_options[key] }
}, { immediate: true, flush: 'sync' })
const options = computed(() => local.model_options[configKey.value])
const lastOptions = new Map()
function setOverride(key, enabled) {
  const id = configKey.value + '/' + key
  if (!enabled) lastOptions.set(id, options.value[key])
  options.value[key] = enabled ? lastOptions.get(id) ?? meta.hyOptions[key] : null
}

const measuring = computed(() => session.configStatus?.calibrating === true)
const updatePending = ref(false)
const canUpdate = computed(() => {
  const saved = committed.value.llama_cpp_local
  const state = session.configStatus
  return local.max_translate_time_enabled && !session.firstRun && !state?.failed
    && state?.running != null && state.running === state.written
    && committed.value.translation_backend === 'llama_cpp_local'
    && saved.model === local.model
    && saved.model_path === local.model_path && saved.llama_path === local.llama_path
    && ['parallel', 'ctx_size', 'port', 'n_predict', 'cache_ram'].every(key => saved[key] === local[key])
})
async function updateTime() {
  if (!canUpdate.value || updatePending.value || measuring.value) return
  updatePending.value = true
  const model = local.model
  try {
    // Update measures only the running model. Leave all other draft fields alone.
    local.max_translate_time_by_model[model] = committed.value.llama_cpp_local.max_translate_time_by_model[model]
    await rpc('updateTranslateTime', { model })
  } catch (error) { report(error) }
  finally { updatePending.value = false }
}
async function setTimeLimitEnabled(event) {
  if (!event.target.checked) {
    local.max_translate_time_enabled = false
    return
  }
  if (local.max_translate_time_enabled) return
  if (local.parallel === 1) {
    if (!session.firstRun) {
      event.target.checked = false
      const accepted = await ask(t('max_translate_time_restart'),
        [[false,t('local_cancel')],[true,t('settings_confirm')]])
      if (!accepted) return
    }
    local.parallel = 2
    local.ctx_size *= 2
    local.max_translate_time_enabled = true
    // Measure against the new server configuration after restart.
    local.max_translate_time_by_model[local.model] = null
    if (!session.firstRun) await confirm()
    return
  }
  local.max_translate_time_enabled = true
  if (canUpdate.value) {
    await updateTime()
  } else {
    // No matching running server yet; measure after the settings are saved.
    local.max_translate_time_by_model[local.model] = null
    if (!session.firstRun) report(Error(t('max_translate_time_unavailable')))
  }
}

const serverParams = [
  ['ctx_size', 0, 2147483647], ['n_predict', -2, 2147483647],
  ['parallel', -1, 2147483647], ['port', 1, 65535],
]
const sampling = [
  ['top_p', 0, 1, .01], ['top_k', -1, 2147483647, 1],
  ['min_p', 0, 1, .01], ['repeat_penalty', 0, 100, .01],
]
const gateway = computed(() => {
  const port = plamo.value ? local.port : meta.hyPort
  return port ? 'http://127.0.0.1:' + port + meta.chatPath : ''
})
const copied = ref(false)
async function copyURL() {
  try {
    await navigator.clipboard.writeText(gateway.value)
    copied.value = true
    setTimeout(() => { copied.value = false }, 1800)
  } catch (error) { report(error) }
}
async function browseGlossary() {
  try {
    const path = await pick('glossary', local.glossary_path || undefined)
    if (path) local.glossary_path = path
  } catch (error) { report(error) }
}
</script>

<template>
  <section class="group">
    <div class="fields">
      <label>{{ t('translation_backend') }}
        <select v-model="draft.translation_backend">
          <option value="llama_cpp_local">{{ t('translation_llama_local') }}</option>
          <option value="openai_compatible">{{ t('translation_openai') }}</option>
        </select>
      </label>
      <label>{{ t('label_timeout') }}<NumberInput v-model="draft.timeout" :min="1" :max="60" unit="s" /></label>
      <div class="wide">
        <label for="glossary">{{ t('glossary_path_label') }}</label>
        <div class="path-row">
          <input id="glossary" v-model.trim="local.glossary_path" spellcheck="false" placeholder="UTF-8">
          <button :title="t('subwin_bg_image_select')" :aria-label="t('subwin_bg_image_select')" @click="browseGlossary">
            <FolderSearch :size="16"/>
          </button>
          <button :title="t('local_open_folder')" :aria-label="t('local_open_folder')" :disabled="!local.glossary_path"
                  @click="openPath(local.glossary_path,'parent')"><FolderOpen :size="16"/></button>
          <button :disabled="!local.glossary_path" :title="t('glossary_open_hint')" @click="openPath(local.glossary_path,'glossary')">
            <ExternalLink :size="15"/>{{ t('glossary_open') }}
          </button>
        </div>
      </div>
      <label class="check wide" :title="t('hide_same_language_subtitles_hint')">
        <input id="hide-same-language-subtitles" type="checkbox" v-model="draft.hide_same_language_subtitles">
        {{ t('hide_same_language_subtitles') }}
      </label>
    </div>
  </section>
  <ApiModels v-if="!useLocal"/>
  <section v-else class="group">
    <h3>{{ t('group_llama_local') }}</h3>
    <div class="fields">
      <AssetPath group="llama" :label="t('local_llama_path')" />
      <label>{{ t('local_model') }}
        <select class="font-system" v-model="local.model" :title="local.model">
          <option v-for="key in meta.translationModels" :key="key">{{ key }}</option>
        </select>
      </label>
      <label :title="t('context_turns_hint')">{{ t('label_context_turns') }}
        <NumberInput v-model="local.context_turns" :max="meta.maxContextTurns" />
      </label>
      <AssetPath group="translation" :label="t('local_model_path')" />
      <div class="wide timing">
        <label class="check" :title="t('max_translate_time_hint')">
          <input id="max-translate-enabled" type="checkbox" :checked="local.max_translate_time_enabled"
                 @change="setTimeLimitEnabled">
          {{ t('max_translate_time') }}
        </label>
        <NumberInput id="max-translate-time" :key="local.model" :aria-label="t('max_translate_time')"
                     v-model="local.max_translate_time_by_model[local.model]" nullable :min="1" unit="ms"
                     :disabled="!local.max_translate_time_enabled || measuring || updatePending" />
        <button id="update-translate-time" :disabled="!canUpdate || measuring || updatePending"
                :title="t(canUpdate ? 'max_translate_time_hint' : 'max_translate_time_unavailable')" @click="updateTime">
          {{ t(measuring || updatePending ? 'max_translate_time_measuring' : 'max_translate_time_update') }}
        </button>
        <small v-if="local.max_translate_time_enabled" class="muted">{{ t('max_translate_time_hint') }}</small>
        <small v-if="canUpdate && session.configStatus?.calibrationFailed" role="alert">{{ t('max_translate_time_failed') }}</small>
      </div>
      <label v-for="[key,min,max] in serverParams" :key="key">
        --{{ key.replaceAll('_', '-') }} {{ key === 'port' ? (plamo ? '· Chat Completions' : '· llama-server') : '' }}
        <NumberInput :id="'llama-' + key.replaceAll('_', '-')" v-model="local[key]" :min="min" :max="max" />
      </label>
      <details class="wide">
        <summary>{{ t('label_advanced_params') }}</summary>
        <div class="fields">
          <label>temperature<NumberInput v-model="options.temperature" :max="100" :step=".01" /></label>
          <label>--cache-ram<NumberInput v-model="local.cache_ram" :min="-1" /></label>
          <div v-for="[key,min,max,step] in sampling" :key="key">
            <label class="check" :title="t('override_hint')">
              <input type="checkbox" :checked="options[key] != null" @change="setOverride(key, $event.target.checked)">
              {{ key }}
            </label>
            <NumberInput :aria-label="key" :model-value="options[key] ?? meta.hyOptions[key]"
                         :disabled="options[key] == null" :min="min" :max="max" :step="step"
                         @update:model-value="options[key] = $event" />
          </div>
          <label class="check wide"><input type="checkbox" v-model="options.no_prefill_assistant">--no-prefill-assistant</label>
        </div>
      </details>
    </div>
    <div v-if="gateway" class="gateway">
      <div class="muted">{{ t('local_openai_gateway_hint') }}</div>
      <div class="path-row">
        <input aria-label="Chat Completions URL" readonly :value="gateway" @click="$event.target.select()">
        <button @click="copyURL"><ClipboardCopy :size="15"/>{{ t(copied ? 'local_link_copied' : 'local_copy_link') }}</button>
      </div>
      <div>
        <button class="ghost" @click="openPath(meta.flusherUrl)">YoutubeLiveChatFlusher <ExternalLink :size="13"/></button>
        <span class="muted">POST · {{ t('label_api_key') }} <span class="font-system">{{ meta.flusherKey }}</span></span>
      </div>
    </div>
  </section>

  <section class="group">
    <h3>{{ promptTitles[profile][0] }} · {{ t(promptTitles[profile][1]) }}</h3>
    <div class="fields">
      <label v-if="!useLocal" class="wide">{{ t('label_prompt_preset') }}
        <select :value="promptPreset" @change="draft.translation_prompts[profile] = meta.promptPresets[$event.target.value]">
          <option v-for="(_,key) in meta.promptPresets" :key="key" :value="key">{{ t('prompt_'+key) }}</option>
          <option disabled value="custom">{{ t('prompt_custom') }}</option>
        </select>
      </label>
      <span v-else-if="plamo" class="wide muted">{{ t('plamo_prompt_hint') }}</span>
      <textarea class="wide" :aria-label="t(promptTitles[profile][1])" rows="6"
                v-model="draft.translation_prompts[profile]" spellcheck="false"></textarea>
    </div>
    <div class="actions">
      <button @click="draft.translation_prompts[profile] = meta.promptDefaults[profile]">
        <RotateCcw :size="15"/>{{ t('btn_restore_default') }}
      </button>
    </div>
  </section>
</template>

<style scoped>
.timing { display:flex; flex-wrap:wrap; align-items:center; gap:6px 12px; }
.timing .number-field { flex:1; min-width:100px; max-width:165px; }
.timing small { flex-basis:100%; font-size:12px; }
.gateway { border-top:1px solid var(--border); padding-top:12px; margin-top:16px; }
.gateway .ghost { color:var(--accent); padding-left:0; }
.gateway .muted { font-size:12px; }
.path-row { margin-top:6px; }
</style>
