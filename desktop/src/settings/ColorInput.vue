<script setup>
defineProps({ modelValue: String, disabled: Boolean })
defineEmits(['update:modelValue'])
</script>

<template>
  <span class="color-field">
    <input type="color" :value="modelValue" :disabled="disabled"
           @input="$emit('update:modelValue', $event.target.value)">
    <code>{{ modelValue }}</code>
  </span>
</template>

<style scoped>
.color-field { display:flex; align-items:center; gap:9px; }
.color-field code { text-transform:uppercase; font-size:12px; }
.color-field input { width:34px; height:30px; padding:2px; cursor:pointer; }
.color-field input::-webkit-color-swatch-wrapper { padding:1px; }
.color-field input::-webkit-color-swatch { border:none; border-radius:4px; }
</style>
