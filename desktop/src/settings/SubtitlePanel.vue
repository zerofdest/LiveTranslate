<script setup>
import { computed, inject, nextTick, onMounted, ref } from 'vue'
import { ArrowUp, ArrowDown, ClipboardCopy, Plus, RotateCcw, Trash2 } from '@lucide/vue'
import { rpc, uiParts } from '../bridge.js'
import UiText from '../UiText.vue'
import { clone } from './fields.js'
import ImagePath from './ImagePath.vue'
import NumberInput from './NumberInput.vue'
import ColorInput from './ColorInput.vue'
import FontPicker from './FontPicker.vue'

const { draft, t, meta, report } = inject('editor')
const sub = draft.subtitle_mode
const obsStatus = ref(null)
const obsBusy = ref(false)
const obsFailed = computed(() => obsStatus.value?.requestedPort != null &&
  obsStatus.value.requestedPort !== obsStatus.value.activePort)
const obsURL = computed(() => {
  if (!obsStatus.value) return ''
  // On failure only offer an address that still works. Otherwise preserve
  // the existing preview while the user edits the next port.
  if (obsFailed.value) return obsStatus.value.url || ''
  return `http://127.0.0.1:${sub.obs_port ?? meta.subtitleDefaults.obs_port}/`
})
const copiedObsURL = ref('')
const canCopy = !!navigator.clipboard?.writeText

async function refreshObs(retry = false) {
  if (obsBusy.value) return
  obsBusy.value = true
  try {
    obsStatus.value = await rpc(retry ? 'retryObs' : 'obsStatus')
  } catch (error) { report(error) }
  finally { obsBusy.value = false }
}
onMounted(() => refreshObs())

async function copyObsURL() {
  const url = obsURL.value
  try {
    await navigator.clipboard.writeText(url)
    copiedObsURL.value = url
  } catch (error) { report(error) }
}

const choices = {
  original: 'subwin_original', primary_translation: 'subwin_primary_translation', translation: 'subwin_extra_translation',
}
const animations = ['none','fade','slide_up','slide_down','slide_left','slide_right']
const index = ref(0)
const confirm = ref()
const active = computed(() => sub.lines[index.value])
const languages = computed(() => {
  const isPlamo = draft.translation_backend === 'llama_cpp_local'
    ? meta.plamoModels.includes(draft.llama_cpp_local.model)
    : /plamo/i.test(draft.models[draft.active_model]?.model)
  return isPlamo ? meta.plamoTargets : meta.targets
})
const primary = computed(() => languages.value.some(([lang]) => lang === draft.target_language) ? draft.target_language : 'en')
function lineLanguage(line) {
  return line.type === 'primary_translation' ? primary.value : line.lang
}
function changeType() {
  if (active.value.type === 'translation') active.value.lang ||= meta.extraLine.lang
  else delete active.value.lang
}
async function add() {
  sub.lines.push(clone(meta.extraLine))
  index.value = sub.lines.length - 1
  await nextTick()
  document.querySelector('#line-role')?.focus()
}
function remove() {
  if (sub.lines.length < 2) return
  sub.lines.splice(index.value, 1)
  index.value = Math.min(sub.lines.length - 1, index.value)
}
function move(delta) {
  const to = index.value + delta
  if (to < 0 || to >= sub.lines.length) return
  const [item] = sub.lines.splice(index.value, 1)
  sub.lines.splice(to, 0, item)
  index.value = to
}
function reset() {
  const { window_x, window_y, enabled, obs_enabled, obs_port } = sub
  Object.assign(sub, clone(meta.subtitleDefaults), { window_x, window_y, enabled, obs_enabled, obs_port })
  index.value = 0
  confirm.value.close()
}
</script>

<template>
  <section class="group">
    <h3>
      {{ t('subwin_show') }}
      <button @click="confirm.showModal()"><RotateCcw :size="15"/>{{ t('subwin_reset') }}</button>
    </h3>
    <dialog ref="confirm" :aria-label="t('subwin_reset')" @keydown.esc.stop>
      <p>{{ t('subwin_reset_confirm') }}</p>
      <div class="actions">
        <button @click="confirm.close()">{{ t('local_cancel') }}</button>
        <button class="primary" @click="reset">{{ t('subwin_reset') }}</button>
      </div>
    </dialog>
    <div class="fields">
      <label class="check"><input type="checkbox" v-model="sub.enabled">{{ t('subwin_enabled') }}</label>
      <label class="check" :title="t('subwin_click_through_hint')">
        <input type="checkbox" v-model="sub.click_through">{{ t('click_through') }}
      </label>
      <label>{{ t('subwin_window_width') }}<NumberInput v-model="sub.window_width" :min="200" :max="3840" unit="px"/></label>
      <label>{{ t('subwin_sentences') }}
        <NumberInput v-if="draft.crispasr_local.periodic_asr" id="subtitle-sentences"
                     :model-value="1" disabled :title="t('crispasr_periodic_asr')"/>
        <NumberInput v-else id="subtitle-sentences" v-model="sub.sentences" :min="1" :max="50"/>
      </label>
      <label>{{ t('subwin_line_spacing') }}<NumberInput v-model="sub.line_spacing" :max="40" unit="px"/></label>
      <label>{{ t('subwin_border_radius') }}<NumberInput v-model="sub.border_radius" :max="30" unit="px"/></label>
      <label>{{ t('subwin_bg_color') }}<ColorInput v-model="sub.bg_color" :disabled="!!sub.bg_image"/></label>
      <label>{{ t('subwin_bg_opacity') }}
        <span class="range">
          <input type="range" min="0" max="255" v-model.number="sub.bg_opacity" :disabled="!!sub.bg_image">
          <output>{{ Math.round(sub.bg_opacity / 2.55) }}%</output>
        </span>
      </label>
      <ImagePath v-model="sub.bg_image"/>
    </div>
  </section>

  <section class="group">
    <h3>{{ t('obs_subtitle_title') }}</h3>
    <div class="fields">
      <label class="check"><input type="checkbox" v-model="sub.obs_enabled">{{ t('obs_subtitle_enable') }}</label>
      <label>{{ t('obs_subtitle_port') }}<NumberInput v-model="sub.obs_port" :min="1024" :max="65535"/></label>
      <div class="wide actions" v-if="obsFailed">
        <span role="alert"><UiText :message="uiParts('obs_bind_failed', {port: obsStatus.requestedPort})"/></span>
        <button v-if="sub.obs_enabled && sub.obs_port === obsStatus.requestedPort"
                :disabled="obsBusy" @click="refreshObs(true)"><RotateCcw :size="15"/>{{ t('obs_retry') }}</button>
      </div>
      <div v-if="obsURL" class="wide obs-url">
        <label for="obs-subtitle-url">{{ t(obsStatus.url === obsURL ? 'obs_active_url' : 'obs_subtitle_url') }}</label>
        <div class="path-row">
          <input id="obs-subtitle-url" readonly :value="obsURL" @click="$event.target.select()">
          <button v-if="canCopy" @click="copyObsURL"><ClipboardCopy :size="15"/>
            {{ t(copiedObsURL === obsURL ? 'local_link_copied' : 'local_copy_link') }}
          </button>
        </div>
      </div>
    </div>
    <p class="muted obs-hint">{{ t('obs_subtitle_setup') }}</p>
    <p class="muted obs-hint">{{ t('obs_subtitle_scene') }}</p>
  </section>

  <section class="group">
    <h3>{{ t('subwin_text_lines') }}<button @click="add"><Plus :size="15"/>{{ t('btn_add') }}</button></h3>
    <div class="layers">
      <button v-for="(line, i) in sub.lines" :key="i" :aria-pressed="i===index" @click="index = i"
              :class="{selected: index === i, off: !line.enabled}">
        <i :style="{backgroundColor:line.color}" /><span>{{ t(choices[line.type] || 'subwin_original') }}<span v-if="lineLanguage(line)" class="font-system"> · {{ lineLanguage(line) }}</span></span>
        <small><span class="font-system">{{ line.font_family }}</span> · <span class="font-mono">{{ line.font_size }}</span> pt</small>
      </button>
    </div>
    <template v-if="active">
      <div class="actions">
        <label class="check"><input type="checkbox" v-model="active.enabled">{{ t('subwin_enabled') }}</label>
        <button :disabled="!index" @click="move(-1)" :aria-label="t('subwin_move_up')"><ArrowUp :size="15"/></button>
        <button :disabled="index === sub.lines.length - 1" @click="move(1)" :aria-label="t('subwin_move_down')"><ArrowDown :size="15"/></button>
        <button :disabled="sub.lines.length < 2" @click="remove"><Trash2 :size="15"/>{{ t('btn_remove') }}</button>
      </div>
      <div class="fields" :key="index">
        <label>{{ t('subwin_line_type') }}
          <select v-model="active.type" @change="changeType" id="line-role">
            <option v-for="(title, role) in choices" :key="role" :value="role">{{ t(title) }}</option>
          </select>
        </label>
        <label>{{ t('subwin_target_lang') }}
          <select v-if="active.type === 'translation'" v-model="active.lang"
                  :class="{'font-system':!languages.some(([code]) => code === active.lang)}">
            <option class="font-system" v-if="!languages.some(([code]) => code === active.lang)" :value="active.lang" disabled>{{ active.lang }}</option>
            <option class="font-ui" v-for="[code,name] in languages" :key="code" :value="code">{{ code }} · {{ name }}</option>
          </select>
          <input v-else disabled :value="active.type === 'primary_translation' ? primary : draft.asr_language">
        </label>
        <FontPicker :label="t('subwin_font')" v-model="active.font_family"/>
        <label>{{ t('subwin_font_size') }}<NumberInput v-model="active.font_size" :min="8" :max="120" unit="pt" /></label>
        <label>{{ t('subwin_color') }}<ColorInput v-model="active.color"/></label>
        <label>{{ t('subwin_opacity') }}
          <span class="range">
            <input type="range" min="0" max="255" v-model.number="active.opacity">
            <output>{{ Math.round(active.opacity / 2.55) }}%</output>
          </span>
        </label>
        <label>{{ t('subwin_align') }}
          <select v-model="active.align">
            <option v-for="pos in ['left','center','right']" :key="pos" :value="pos">{{ t('subwin_align_'+pos) }}</option>
          </select>
        </label>
        <label class="check"><input v-model="active.outline_enabled" type="checkbox">{{ t('subwin_outline') }}</label>
        <label>{{ t('subwin_outline_color') }}<ColorInput v-model="active.outline_color" :disabled="!active.outline_enabled"/></label>
        <label>{{ t('subwin_outline_width') }}
          <NumberInput v-model="active.outline_width" :max="10" unit="px" :disabled="!active.outline_enabled"/>
        </label>
        <ImagePath v-model="active.bg_image"/>
        <label v-for="motion in ['entry','exit']" :key="motion">{{ t('subwin_'+motion+'_anim') }}
          <select v-model="active[motion + '_animation']">
            <option v-for="key in animations" :key="key" :value="key">{{ t('subwin_anim_'+key) }}</option>
          </select>
        </label>
        <label>{{ t('subwin_anim_duration') }}<NumberInput v-model="active.animation_duration" :min="50" :max="3000" unit="ms"/></label>
      </div>
    </template>
  </section>

  <section class="group">
    <h3>{{ t('subwin_animation') }}</h3>
    <div class="fields">
      <label class="wide">{{ t('subwin_auto_hide') }}
        <NumberInput v-model="sub.auto_hide_timeout" :max="120" :unit="t('subwin_auto_hide_sec')"/>
      </label>
      <label>{{ t('subwin_hide_animation') }}
        <select v-model="sub.auto_hide_animation">
          <option v-for="key in ['none','fade','slide_down']" :key="key" :value="key">{{ t('subwin_anim_'+key) }}</option>
        </select>
      </label>
      <label>{{ t('subwin_hide_duration') }}<NumberInput v-model="sub.auto_hide_duration" :min="50" :max="3000" unit="ms"/></label>
      <template v-if="!draft.crispasr_local.periodic_asr">
        <label>{{ t('subwin_translation_length_threshold_1') }}
          <NumberInput v-model="sub.translation_length_threshold_1" :min="1" :max="sub.translation_length_threshold_2 - 1"/>
        </label>
        <label>{{ t('subwin_translation_length_threshold_2') }}
          <NumberInput v-model="sub.translation_length_threshold_2" :min="sub.translation_length_threshold_1 + 1" :max="10000"/>
        </label>
        <label v-for="key in ['min_display_ms_short','min_display_ms_medium','min_display_ms_long']" :key="key">
          {{ t('subwin_' + key) }}<NumberInput v-model="sub[key]" :max="10000" unit="ms"/>
        </label>
      </template>
    </div>
  </section>
</template>

<style scoped>
.layers { display:grid; gap:5px; }
.layers button { display:grid; grid-template-columns:10px 1fr auto; gap:12px; text-align:left; min-height:36px; height:auto; white-space:normal; }
.layers i { width:10px; height:10px; border-radius:100%; outline:1px solid var(--border); }
.layers small { color:var(--muted); }
.layers .off { opacity:.65; }
.layers .selected { border-color:var(--accent); }
.actions .check { margin-right:auto; }
.actions + .fields { margin-top:15px; border-top:1px solid var(--border); padding-top:15px; }
.obs-url .path-row { margin-top:6px; }
.obs-hint { margin-top:10px; }
</style>
