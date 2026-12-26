<script setup>
import { inject } from 'vue'
import { ImagePlus, X } from 'lucide-vue-next'
import { pick } from '../bridge.js'
import { imagePath } from './fields.js'
const { report, t, meta } = inject('editor')
const props = defineProps({ modelValue: String })
const emit = defineEmits(['update:modelValue'])
async function choose() {
  try {
    const path = await pick('image', props.modelValue || undefined)
    if (path) emit('update:modelValue', imagePath(path, meta.root))
  } catch (error) { report(error) }
}
</script>

<template>
  <div class="wide">
    <div>{{ t('subwin_bg_image') }}</div>
    <div class="path-row">
      <input :aria-label="t('subwin_bg_image')" :value="modelValue"
             @input="emit('update:modelValue', $event.target.value.trim())" spellcheck="false">
      <button @click="choose"><ImagePlus :size="15"/>{{ t('subwin_bg_image_select') }}</button>
      <button :disabled="!modelValue" :aria-label="t('subwin_bg_image_clear')" :title="t('subwin_bg_image_clear')"
              @click="emit('update:modelValue', '')"><X :size="15"/></button>
    </div>
  </div>
</template>

<style scoped>
.path-row { margin-top:6px; }
</style>
