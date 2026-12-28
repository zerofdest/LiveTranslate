<script setup>
import { ref,computed,nextTick,watch,onMounted } from 'vue'
import { X, Trash2 } from '@lucide/vue'
import { t } from './bridge.js'
const props=defineProps({logs:Array})
defineEmits(['close','clear'])
const debug=ref(false), follow=ref(true), list=ref()
const visible = computed(()=>debug.value?props.logs:props.logs.filter(x=>x.level!=='DEBUG'))
function scroll(){if(follow.value) nextTick(()=>{if(list.value) list.value.scrollTop=list.value.scrollHeight})}
watch(()=>[props.logs.at(-1),debug.value,follow.value],scroll)
onMounted(scroll)
</script>
<template>
<section class="logs">
  <header><b>{{ t('window_log') }}</b>
    <label><input type="checkbox" v-model="debug"> Debug</label>
    <label><input type="checkbox" v-model="follow"> {{ t('auto_scroll') }}</label>
    <button class="ghost" @click="$emit('clear')" :title="t('clear')"><Trash2 :size="15"/></button>
    <button class="ghost" @click="$emit('close')" :title="t('local_close')"><X :size="16"/></button>
  </header>
  <div ref="list" class="font-mono"><p v-for="row in visible" :key="row.n" :class="row.level"><time>{{ row.time }}</time> {{row.level}} · {{row.text}}</p></div>
</section>
</template>
<style scoped>
.logs { flex:1; min-height:0; display:flex; flex-direction:column; background:#10141b; color:#e8edf4 }
.logs header { display:flex; align-items:center; gap:10px; padding:4px 10px; font-size:12px }
.logs b { margin-right:auto }
.logs>div { flex:1; overflow:auto; user-select:text; padding:0 12px; font-size:12px; line-height:1.5; overflow-wrap:anywhere; white-space:pre-wrap }
.logs time,.DEBUG { color:#91a0b5 }
.ERROR,.CRITICAL { color:var(--danger) }
.WARNING { color:#ffc973 }
</style>
