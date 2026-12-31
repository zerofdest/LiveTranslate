<script setup>
import { nextTick, ref, watch } from 'vue'
import { bounded } from './fields.js'

defineOptions({ inheritAttrs: false })
const props = defineProps({
  modelValue: Number,
  min: { type: Number, default: 0 },
  max: { type: Number, default: 2147483647 },
  step: { type: Number, default: 1 },
  unit: String,
  disabled: Boolean,
  nullable: Boolean,
})
const emit = defineEmits(['update:modelValue'])
const editing = ref(false)
const text = ref(props.modelValue)
watch(() => props.modelValue, value => { if (!editing.value) text.value = value })
function commit() {
  editing.value = false
  if (props.nullable && (text.value === '' || text.value == null)) {
    text.value = null
    emit('update:modelValue', null)
    return
  }
  const value = Number(text.value)
  text.value = text.value !== '' && Number.isFinite(value)
    ? bounded(value, props.min, props.max, props.step)
    : props.modelValue
  emit('update:modelValue', text.value)
  // A derived setting can map typed input back to the current effective value.
  nextTick(() => { if (!editing.value) text.value = props.modelValue })
}
</script>

<template>
  <span class="number-field">
    <input v-bind="$attrs" v-model="text" type="number" :min="min" :max="max" :step="step" :disabled="disabled"
           @focus="editing = true" @blur="commit" @keydown.enter.prevent="$event.target.blur()">
    <span v-if="unit">{{ unit }}</span>
  </span>
</template>

<style scoped>
.number-field { display:flex; align-items:center; gap:8px; font-variant-numeric:tabular-nums; }
.number-field input { flex:1; width:0; min-width:58px; }
.number-field span { font-size:12px; white-space:nowrap; }
</style>
