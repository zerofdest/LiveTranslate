<script setup>
import { shallowRef, onUnmounted, computed } from 'vue'
import { on, session } from './bridge.js'
const audio = shallowRef({rms:0})
const stats = shallowRef({})
const info = shallowRef({})
const disposers = [on('monitor', x=>audio.value=x),on('stats',x=>stats.value=x),on('resources',x=>info.value=x)]
onUnmounted(()=>disposers.forEach(fn=>fn()))
const level = v => Math.min(100,Math.trunc(v*500))
const bars = computed(()=>{
  const {rms,mic,vad}=audio.value
  return [
    {name:'RMS',value:level(rms),color:'var(--accent)'},
    ...(mic == null ? [] : [{name:'MIC',value:level(mic),color:'#d699ed'}]),
    ...(vad ? [{name:'VAD',value:Number((vad.probability*100).toFixed(1)),color:vad.status==='SPEECH'?'#f5cb80':'#9ca8bf',vad}] : [])
  ]
})
</script>
<template>
<footer>
  <div class="meters">
    <div v-for="bar of bars" :key="bar.name" :title="bar.vad ? [bar.vad.status,bar.vad.neg_threshold,bar.vad.threshold].join(' · ') : ''">
      {{ bar.name }} <div class="track">
        <div class="fill" :style="{background:bar.color,transform:'scaleX('+bar.value/100+')'}"></div>
        <template v-if="bar.vad">
          <i :style="{left:bar.vad.neg_threshold*100+'%'}"></i>
          <i :style="{left:bar.vad.threshold*100+'%',background:'#ffb454'}"></i>
        </template>
      </div><span>{{ bar.value }}%</span>
    </div>
  </div>
  <div class="stats">
    <span>ASR <b>{{ stats.asr||0 }}</b></span><span>TL <b>{{ stats.translated||0 }}</b></span>
    <span :title="'IN '+(stats.prompt||0)+' · OUT '+(stats.completion||0)">TOK <b>{{ (stats.prompt||0)+(stats.completion||0) }}</b></span>
    <span v-if="stats.cost>0">{{ session.locale==='zh'?'¥':'$' }}{{ stats.cost.toFixed(4) }}</span>
    <span title="Python CPU" style="margin-left:auto">CPU <b>{{ info.cpu ?? '–' }}%</b></span>
    <span title="Python RSS">RAM <b>{{ info.rss?.toFixed(0) ?? '–' }} MB</b></span>
  </div>
</footer>
</template>
<style scoped>
footer { padding:8px 14px 9px; font:11px/1.4 Consolas,monospace; color:var(--muted); border-top:1px solid var(--edge) }
.meters,.stats,.meters>div { display:flex; align-items:center; gap:14px }
.meters>div { flex:1; gap:8px }
.track { flex:1; height:5px; border-radius:3px; background:#8395ab40; position:relative }
.track i { width:2px; position:absolute; top:-2px; height:9px; background:#79b8ff }
.fill { width:100%; height:100%; border-radius:3px; transform-origin:left; transition:transform 80ms linear }
.meters span { text-align:right; min-width:28px }
.stats { margin-top:4px; gap:12px }
.stats b { color:var(--text); font-weight:400 }
@media(max-height:325px){footer {padding-block:4px}.stats {margin-top:1px}}
@media(max-width:480px){.stats,.meters {gap:6px}.meters>div{gap:4px}}
</style>
