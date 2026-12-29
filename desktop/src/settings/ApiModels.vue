<script setup>
import { inject, nextTick, ref } from 'vue'
import { uiParts } from '../bridge.js'
import UiText from '../UiText.vue'
import NumberInput from './NumberInput.vue'
import { clone, modelRecord, parseExtra } from './fields.js'

const { draft, meta, t } = inject('editor')
const controls = [
  ['temperature', 0, 2, .01], ['top_p', 0, 1, .01], ['max_tokens', 1, 32768, 1],
  ['frequency_penalty', -2, 2, .01], ['presence_penalty', -2, 2, .01], ['seed', 0, 2000000000, 1],
]
const thinking = ['auto', 'deepseek', 'qwen', 'vllm', 'openai', 'off']
const dialog = ref()
const editing = ref(-1)
const model = ref(null)
const proxyMode = ref()
const proxyUrl = ref('')
const extra = ref('')
const error = ref('')

async function edit(index = -1) {
  const item = index < 0 ? {} : clone(draft.models[index])
  editing.value = index
  model.value = { ...meta.apiDefaults, ...item, overrides: item.overrides || {} }
  const proxy = item.proxy || 'none'
  proxyMode.value = ['none','system'].includes(proxy) ? proxy : 'custom'
  proxyUrl.value = proxyMode.value === 'custom' ? proxy : ''
  extra.value = item.extra_body ? JSON.stringify(item.extra_body, null, 2) : ''
  error.value = ''
  await nextTick()
  dialog.value.showModal()
}
function duplicate() {
  const copy = clone(draft.models[draft.active_model])
  copy.name += ' (copy)'
  draft.models.push(copy)
  draft.active_model = draft.models.length - 1
}
function remove() {
  if (draft.models.length <= 1) return
  draft.models.splice(draft.active_model, 1)
  draft.active_model = Math.min(draft.active_model, draft.models.length - 1)
}
function toggleOverride(key, on) {
  const params = model.value.overrides
  if (on) params[key] = meta.overrideDefaults[key]
  else delete params[key]
}
function save() {
  document.activeElement?.blur()
  try {
    const data = modelRecord(model.value, proxyMode.value, proxyUrl.value, parseExtra(extra.value))
    if (!data.name || !data.model) {
      error.value = [...uiParts('label_display_name'), {text:' / ',data:false}, ...uiParts('label_model')]
      return
    }
    if (editing.value < 0) {
      draft.models.push(data)
      draft.active_model = draft.models.length - 1
    } else {
      draft.models[editing.value] = data
    }
    dialog.value.close()
  } catch (e) {
    error.value = ['invalid_api_base','invalid_proxy'].includes(e.message)
      ? uiParts(e.message) : [...uiParts('extra_body_invalid'), {text:' · ',data:false}, {text:e.message,data:true}]
  }
}
</script>

<template>
  <section class="group">
    <h3>{{ t('group_active_model') }}</h3>
    <div class="model-list" role="radiogroup" :aria-label="t('group_model_configs')">
      <label v-for="(item, i) in draft.models" :key="i" class="choice"
             :class="{ chosen: draft.active_model === i }" @dblclick="edit(i)">
        <input v-model="draft.active_model" type="radio" :value="i" name="active_model">
        <span class="font-system"><b>{{ item.name }}</b><small>{{ item.model }} · {{ item.api_base }}</small></span>
      </label>
    </div>
    <div class="actions">
      <button @click="edit()">{{ t('btn_add') }}</button>
      <button @click="edit(draft.active_model)">{{ t('btn_edit') }}</button>
      <button @click="duplicate">{{ t('btn_duplicate') }}</button>
      <button :disabled="draft.models.length <= 1" @click="remove">{{ t('btn_remove') }}</button>
    </div>
    <dialog ref="dialog" aria-labelledby="api-heading" @close="model = null" @keydown.esc.stop>
      <form v-if="model" @submit.prevent="save" autocomplete="off" novalidate>
        <h3 id="api-heading">{{ t(editing < 0 ? 'dialog_add_model' : 'dialog_edit_model') }}</h3>
        <div class="fields api-scroll">
          <label>{{ t('label_display_name') }}<input v-model.trim="model.name" autofocus required></label>
          <label>{{ t('label_model') }}<input v-model.trim="model.model" required spellcheck="false"></label>
          <label>{{ t('label_api_base') }}<input v-model.trim="model.api_base" spellcheck="false"></label>
          <label>{{ t('label_api_key') }}<input type="password" v-model.trim="model.api_key" autocomplete="new-password"></label>
          <label>{{ t('label_proxy') }}
            <select v-model="proxyMode">
              <option v-for="mode in ['none','system','custom']" :key="mode" :value="mode">{{ t('proxy_' + mode) }}</option>
            </select>
          </label>
          <label>{{ t('label_proxy_url') }}
            <input v-model.trim="proxyUrl" :disabled="proxyMode !== 'custom'" placeholder="http://127.0.0.1:7890" spellcheck="false">
          </label>
          <label v-for="key in ['input_price', 'output_price']" :key="key" :title="t('cost_hint')">{{ t('label_' + key) }}
            <NumberInput v-model="model[key]" :max="999" :step=".001" :unit="t('price_suffix')" />
          </label>
          <label :title="t('context_turns_hint')">{{ t('label_context_turns') }}
            <NumberInput v-model="model.context_turns" :max="meta.maxContextTurns" />
          </label>
          <label class="check" :title="t('json_response_hint')">
            <input type="checkbox" v-model="model.json_response">{{ t('json_response') }}
          </label>
          <label class="wide" :title="t('thinking_style_hint')">{{ t('label_thinking') }}
            <select v-model="model.thinking_style">
              <option v-for="key in thinking" :key="key" :value="key">{{ t('thinking_style_' + key) }}</option>
            </select>
          </label>
          <details class="wide">
            <summary>{{ t('label_advanced_params') }}</summary>
            <p class="muted">{{ t('override_hint') }}</p>
            <div class="fields">
              <div class="override" v-for="[key, min, max, step] in controls" :key="key">
                <label class="check">
                  <input type="checkbox" :checked="model.overrides[key] != null" @change="toggleOverride(key,$event.target.checked)">
                  {{ t('label_' + key) }}
                </label>
                <NumberInput :model-value="model.overrides[key] ?? meta.overrideDefaults[key]"
                  :disabled="model.overrides[key] == null" :min="min" :max="max" :step="step"
                  :aria-label="t('label_' + key)" @update:model-value="model.overrides[key] = $event" />
              </div>
              <label class="wide" :title="t('extra_body_hint')">{{ t('label_extra_body') }}
                <textarea v-model="extra" rows="4" spellcheck="false" placeholder='{"reasoning_effort":"none"}'></textarea>
              </label>
            </div>
          </details>
        </div>
        <div class="actions">
          <span v-if="error" role="alert"><UiText :message="error"/></span>
          <button type="button" @click="dialog.close()">{{ t('local_cancel') }}</button>
          <button type="submit" class="primary">{{ t('settings_confirm') }}</button>
        </div>
      </form>
    </dialog>
  </section>
</template>

<style scoped>
.model-list { max-height:200px; overflow:auto; display:grid; gap:4px; }
.choice { display:flex; gap:12px; padding:10px 12px; align-items:center; cursor:pointer; border:1px solid transparent; border-radius:8px; }
.chosen { background:color-mix(in srgb,var(--accent) 9%, transparent); border-color:color-mix(in srgb,var(--accent) 55%, transparent); }
.choice span { min-width:0; }
.choice small { display:block; font-size:12px; margin-top:4px; color:var(--muted); overflow-wrap:anywhere; }
.override { display:grid; gap:6px; }
dialog { width:min(675px,94vw); }
form { display:flex; flex-direction:column; gap:16px; max-height:calc(94vh - 50px); }
.api-scroll { overflow:auto; padding:4px 10px 4px 4px; }
</style>
