<script setup>
defineProps({ message: [Array, String] })
</script>

<template>
  <template v-if="Array.isArray(message)">
    <template v-for="(part, i) in message" :key="i"><span v-if="part.data" class="font-system">{{ part.text }}</span><template v-else>{{ part.text }}</template></template>
  </template>
  <span v-else class="font-system">{{ message }}</span>
</template>
