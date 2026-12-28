<script setup>
import { shallowRef, onUnmounted, computed } from 'vue'
import { on, session, t } from './bridge.js'
defineProps({ vadModel: String })
const status = shallowRef(t('crispasr_connecting'))
const staticStatus = computed(()=>['crispasr_connecting','crispasr_connected','crispasr_disconnected']
  .some(key=>status.value===t(key)))
const backendStatus = computed(()=>/^CrispASR \[([^\]]+)\]$/.exec(status.value))
const audio = shallowRef({rms:0})
const stats = shallowRef({})
const info = shallowRef({})
const amount = new Intl.NumberFormat(session.locale.replace('_', '-'), {
  useGrouping: false, maximumSignificantDigits: 6,
})
const disposers = [
  on('status', x=>status.value=x.text), on('monitor', x=>audio.value=x),
  on('stats', x=>stats.value=x), on('resources', x=>info.value=x),
]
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
<footer :style="{'--meter-count':bars.length}">
  <div class="status" :class="{split:audio.vad}">
    <div class="asr"><i :class="{ready:status===t('crispasr_connected')}"></i>
      <span :title="status"><template v-if="backendStatus">CrispASR [<span class="font-system">{{ backendStatus[1] }}</span>]</template><template v-else-if="staticStatus">{{ status }}</template><span v-else class="font-system">{{ status }}</span></span>
    </div>
    <div class="tools">
      <span v-if="audio.vad" class="vad-model font-system">{{ vadModel }}</span>
      <slot/>
    </div>
  </div>
  <div class="meters">
    <div v-for="bar of bars" :key="bar.name" :class="{'vad-meter':bar.vad}"
         :title="bar.vad ? [bar.vad.status,bar.vad.neg_threshold,bar.vad.threshold].join(' · ') : ''">
      <span class="meter-label">{{ bar.name }}</span> <div class="track">
        <div class="fill" :style="{background:bar.color,transform:'scaleX('+bar.value/100+')'}"></div>
        <template v-if="bar.vad">
          <i :style="{left:bar.vad.neg_threshold*100+'%'}"></i>
          <i :style="{left:bar.vad.threshold*100+'%',background:'#ffb454'}"></i>
        </template>
      </div><span class="meter-value font-mono">{{ bar.value }}%</span>
    </div>
  </div>
  <div class="stats">
    <span>ASR <b class="font-mono">{{ stats.asr||0 }}</b></span><span>TL <b class="font-mono">{{ stats.translated||0 }}</b></span>
    <span :title="'IN '+(stats.prompt||0)+' · OUT '+(stats.completion||0)">TOK <b class="font-mono">{{ (stats.prompt||0)+(stats.completion||0) }}</b></span>
    <span v-if="stats.cost>0" :title="t('cost_hint')">{{ t('cost_estimate') }} <b class="font-mono">{{ amount.format(stats.cost) }}</b></span>
    <span title="Python CPU" style="margin-left:auto">CPU <b class="font-mono">{{ info.cpu ?? '–' }}%</b></span>
    <span title="Python RSS">RAM <b class="font-mono">{{ info.rss?.toFixed(0) ?? '–' }} MB</b></span>
  </div>
</footer>
</template>
<style scoped>
footer { padding-bottom:9px; color:var(--muted); font-size:11px }
.status,.asr,.tools,.stats,.meters>div { display:flex; align-items:center }
.status { height:28px; padding-inline:14px }
.asr { gap:7px; flex:1; min-width:0 }
.asr i { border-radius:50%; background:#ffbc79; width:6px; height:6px; flex:none }
.asr i.ready { background:var(--accent) }
.asr span { text-overflow:ellipsis; overflow:hidden; white-space:nowrap }
.tools { margin-right:-5px }
.vad-model { margin-right:auto; white-space:nowrap }
/* The VAD model and its meter share the last column, with or without MIC. */
.status.split,.meters { display:grid; grid-template-columns:repeat(var(--meter-count),minmax(0,1fr)); column-gap:14px }
.status.split .asr { grid-column:1/-2 }
.meters,.stats { padding-inline:14px; font-size:11px; line-height:1.4 }
.meters { border-top:1px solid var(--edge); padding-top:8px }
.meters>div { gap:8px }
.track { flex:1; height:5px; border-radius:3px; background:#8395ab40; position:relative }
.track i { width:2px; position:absolute; top:-2px; height:9px; background:#79b8ff }
.fill { width:100%; height:100%; border-radius:3px; transform-origin:left; transition:transform 80ms linear }
.meter-value { text-align:right; min-width:28px }
.stats { margin-top:4px; gap:4px 12px; flex-wrap:wrap }
.stats b { color:var(--text); font-weight:400 }
@media(max-height:325px){
  footer{padding-bottom:4px}
  .status,.tools :slotted(button){height:22px}
  .meters{padding-top:4px}
  .stats{margin-top:1px}
}
@media(max-width:480px){.stats,.status.split,.meters{column-gap:6px}.meters>div{gap:4px}}
</style>
