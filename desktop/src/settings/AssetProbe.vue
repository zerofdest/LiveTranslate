<script setup>
import { computed, inject } from 'vue'
import { uiParts, validationMessage } from '../bridge.js'
import UiText from '../UiText.vue'
import { CircleCheck, CircleAlert, RefreshCw } from '@lucide/vue'

const props = defineProps({ group: String })
const { status, check } = inject('editor')
const result = computed(() => status[props.group])
</script>

<template>
  <button class="probe ghost" :class="{failed:result?.ready === false && !result?.repair, update:result?.update}"
          :disabled="result?.pending" @click="check(group)">
    <CircleCheck v-if="result?.ready && !result.update" :size="14" class="valid"/>
    <CircleAlert v-else-if="result?.ready === false || result?.update" :size="14"/>
    <RefreshCw v-else :size="13" :class="{ spinning: result?.pending }"/>
    <span><UiText :message="validationMessage(result) || uiParts('local_check_on_focus_out')"/></span>
  </button>
</template>

<style scoped>
.probe { background:transparent; border:none; padding:0; height:auto; min-height:17px; line-height:1.45; text-align:left; justify-self:start; white-space:normal; overflow-wrap:anywhere; font-size:12px; color:var(--muted); }
.probe:hover, .valid { color:var(--accent); }
.probe.update { color:#dca400; }
.probe.failed { color:var(--danger); }
.spinning { animation: checking 1s infinite linear; }
@keyframes checking { to { transform: rotate(360deg); } }
</style>
