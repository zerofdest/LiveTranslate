<script setup>
import { inject } from 'vue'
import { RotateCcw, Scan } from '@lucide/vue'
import NumberInput from './NumberInput.vue'
import ColorInput from './ColorInput.vue'
import FontPicker from './FontPicker.vue'

const { draft, t, meta, resetPositions } = inject('editor')
const style = draft.style
function setPreset(name) {
  if (meta.stylePresets[name]) Object.assign(style, meta.stylePresets[name])
}
function background(color, opacity) {
  return color + Number(opacity).toString(16).padStart(2, '0')
}
</script>

<template>
  <section class="group">
    <h3>{{ t('group_preset') }}</h3>
    <div class="path-row">
      <select :value="style.preset" :aria-label="t('group_preset')" @change="setPreset($event.target.value)">
        <option v-for="(_,name) in meta.stylePresets" :key="name" :value="name">{{ t('preset_' + name) }}</option>
        <option disabled value="custom">{{ t('preset_custom') }}</option>
      </select>
      <button @click="setPreset('default')"><RotateCcw :size="15"/>{{ t('btn_reset_style') }}</button>
    </div>
    <div class="sample">
      <div :style="{ background:background(style.bg_color, style.bg_opacity), borderRadius:style.border_radius + 'px', opacity:style.window_opacity / 100 }">
        <div :style="{ background:background(style.header_color, style.header_opacity) }">
          <small :style="{color:style.timestamp_color}">LiveTranslate · <span class="font-mono">12:34:56</span></small>
        </div>
        <div>
          <div :style="{ color:style.original_color, fontFamily:style.original_font_family, fontSize:style.original_font_size + 'pt' }">
            {{ t('subwin_original') }} · おはようございます。
          </div>
          <div :style="{ color:style.translation_color, fontFamily:style.translation_font_family, fontSize:style.translation_font_size + 'pt' }">
            {{ t('subwin_translation') }} · Good morning.
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="group" @input="style.preset = 'custom'">
    <h3>{{ t('group_text') }}</h3>
    <div class="fields">
      <div v-for="key in ['original','translation']" :key="key" class="font">
        <FontPicker :label="t('label_' + key + '_font')" v-model="style[key + '_font_family']"
                    @update:model-value="style.preset = 'custom'"/>
        <label>{{ t('label_' + key + '_font_size') }}
          <NumberInput v-model="style[key + '_font_size']" :min="6" :max="24" unit="pt"/>
        </label>
        <label>{{ t('label_' + key + '_color') }}<ColorInput v-model="style[key + '_color']"/></label>
      </div>
      <label>{{ t('label_timestamp_color') }}<ColorInput v-model="style.timestamp_color"/></label>
    </div>
  </section>

  <section class="group" @input="style.preset = 'custom'">
    <h3>{{ t('group_background') }}</h3>
    <div class="fields">
      <template v-for="key in ['bg','header']" :key="key">
        <label>{{ t('label_' + key + '_color') }}<ColorInput v-model="style[key + '_color']"/></label>
        <label>{{ t('label_' + key + '_opacity') }}
          <span class="range">
            <input type="range" min="0" max="255" v-model.number="style[key + '_opacity']">
            <output>{{ Math.round(style[key + '_opacity'] / 2.55) }}%</output>
          </span>
        </label>
      </template>
      <label>{{ t('label_border_radius') }}<NumberInput v-model="style.border_radius" :max="30" unit="px"/></label>
      <label>{{ t('label_window_opacity') }}
        <span class="range">
          <input type="range" min="30" max="100" v-model.number="style.window_opacity">
          <output>{{ style.window_opacity }}%</output>
        </span>
      </label>
    </div>
    <div class="actions">
      <button :aria-pressed="resetPositions" :class="{primary:resetPositions}" @click="resetPositions = !resetPositions">
        <Scan :size="15"/>{{ t('btn_reset_positions') }} {{ resetPositions ? '✓' : '' }}
      </button>
    </div>
  </section>
</template>

<style scoped>
.font { display:grid; gap:14px; }
.sample { padding:14px; margin-top:14px; border-radius:10px; background:repeating-conic-gradient(#75889c 0% 25%,#8797ab 0% 50%) 0 / 20px 20px; }
.sample > div { overflow:hidden; line-height:1.5; }
.sample > div > div { padding:10px 16px; }
</style>
