<script setup>
import { ref, shallowRef, computed, nextTick, onMounted, watch } from 'vue'
import { cursorPosition, PhysicalPosition } from '@tauri-apps/api/window'
import { win, on, rpc, sendPosition } from './bridge.js'
import { lineText, holdTime, rgba } from './display.js'
import { fitCaption, movedCaption, restore } from './geometry.js'

const config=shallowRef(null), root=ref(), images=shallowRef({})
const rows=ref([]), hidden=ref(false)
const lines=computed(()=>config.value?.lines.filter(x=>x.enabled)||[])
const content=computed(()=>lines.value.map(line=>rows.value.map(r=>lineText(r,line,lines.value)).filter(Boolean).join(' | ')))
let pending, queued, hideTimer, insertedAt, initial, rev=0, cleared=0, layoutReady=false
let imageGeneration=0, anchor, drag
function clear() {
  cleared++
  initial=queued=null
  clearTimeout(pending)
  clearTimeout(hideTimer)
  insertedAt=0
  hidden.value=false
  rows.value=[]
}
function autoHide() {
  clearTimeout(hideTimer)
  const c=config.value
  if (!c.auto_hide_timeout || !rows.value.length) { hidden.value=false; return }
  hideTimer=setTimeout(()=>{
    hidden.value=true
  },Math.max(0,c.auto_hide_timeout*1000-(performance.now()-insertedAt)))
}
function insert(row,age=0) {
  queued=null
  if (!config.value?.enabled) return
  insertedAt=performance.now()-age*1000
  hidden.value=false
  rows.value=[...rows.value,row].slice(-config.value.sentences)
  autoHide()
}
function schedule(row) {
  clearTimeout(pending)
  const wait=rows.value.length ? holdTime(rows.value.at(-1),config.value)-(performance.now()-insertedAt) : 0
  if(wait>0) {
    queued=row
    pending=setTimeout(()=>insert(queued),Math.ceil(wait))
  } else insert(row)
}
function receive(row) {
  if (!config.value) {
    if (!row.update || initial?.id===row.id) initial=row
    return
  }
  if (!config.value.enabled) return
  if (!row.update) return schedule(row)
  if (queued?.id===row.id) { queued=row; return }
  const index=rows.value.findIndex(r=>r.id===row.id)
  if (index<0) return  // cleared, replaced during a hold, or already scrolled out
  rows.value[index]=row
  if (index!==rows.value.length-1) return
  if (queued) return schedule(queued)
  insertedAt=performance.now()
  hidden.value=false
  autoHide()
}
on('clear',clear)
on('subtitle',receive)
function image(path) {
  return images.value[path] ? 'url("'+images.value[path]+'")' : 'none'
}
async function backgrounds(c) {
  const generation=++imageGeneration
  const urls={}
  const paths=new Set([c,...c.lines].map(x=>x.bg_image).filter(Boolean))
  for (const path of paths) {
    if(generation!==imageGeneration) return
    try { urls[path]=images.value[path] || await rpc('background',{path}) }
    catch(err) { console.warn('Background unavailable',err) }
  }
  if(generation===imageGeneration) images.value=urls
}
const container=computed(()=>{
  const c=config.value
  return c ? {gap:c.line_spacing+'px',borderRadius:c.border_radius+'px',
    backgroundColor:rgba(c.bg_color,c.bg_opacity),backgroundImage:image(c.bg_image)} : {}
})
function lineStyle(line) {
  return {textAlign:line.align,fontSize:line.font_size+'pt',fontFamily:line.font_family+',sans-serif',
    color:rgba(line.color,line.opacity),backgroundImage:image(line.bg_image),
    WebkitTextStroke:line.outline_enabled ? (2*line.outline_width)+'px '+line.outline_color : '0'}
}
const transforms={slide_left:'translateX(-100%)',slide_right:'translateX(100%)',slide_up:'translateY(-100%)',slide_down:'translateY(100%)'}
function animate(el,type,ms,entering,done) {
  for(const a of el.getAnimations()) a.cancel()
  if(!type || type==='none') { done?.(); return }
  const frames=[{opacity:0,transform:transforms[type]||'none'},{opacity:1,transform:'none'}]
  const animation=el.animate(entering?frames:frames.reverse(),{duration:ms,easing:'ease-out'})
  if(done) animation.finished.then(done,done)
}
function transition(el,line,entering,done) {
  animate(el,entering?line.entry_animation:line.exit_animation,line.animation_duration,entering,done)
}
watch(hidden,(off)=>{
  if (!root.value) return
  const el=root.value
  const c=config.value
  el.style.visibility='visible'
  animate(el,c.auto_hide_animation,c.auto_hide_duration,!off,()=>{
    if(hidden.value && off) el.style.visibility='hidden'
  })
})
function fit() {
  if(!layoutReady || !root.value || !config.value?.enabled) return
  const h=Math.ceil(root.value.getBoundingClientRect().height)
  if(!drag && h>0 && Math.abs(h-innerHeight)>1) fitCaption(anchor,h)
}
async function configure() {
  const id=++rev
  const clearVersion=cleared
  const {config:c,last,age}=await rpc('subtitleState')
  if (rev!==id) return
  const old=config.value
  config.value=c
  const place=!old || c.window_width!==old.window_width || (c.window_x==null && old.window_x!=null)
  if (place) layoutReady=false
  if (!c.enabled || c.click_through || place) await finishDrag(null, false)
  if (rev!==id) return
  if (!c.enabled) {
    clear()
    await win.hide()
    return
  }
  if ((!old || !old.enabled) && !rows.value.length) {
    if (initial) insert(initial)
    else if (last && clearVersion===cleared) insert(last,age)
  }
  initial=null
  if (!old || old.click_through!==c.click_through || !old.enabled) await win.setIgnoreCursorEvents(c.click_through)
  if (!old || old.bg_image!==c.bg_image || JSON.stringify(c.lines)!==JSON.stringify(old.lines)) backgrounds(c)
  rows.value=rows.value.slice(-c.sentences)
  if (queued) schedule(queued)
  await nextTick()
  if (place) {
    anchor=await restore(c.window_x,c.window_y,c.window_width,Math.ceil(root.value.getBoundingClientRect().height),'subtitle')
    layoutReady=true
  }
  fit()
  autoHide()
}
let signature
on('settings', s=>{
  const value=JSON.stringify([s.subtitle_mode,s.crispasr_local.periodic_asr])
  if(value!==signature) configure()
  signature=value
})
onMounted(async()=>{
  await configure()
  new ResizeObserver(fit).observe(root.value)
})

function startDrag(event) {
  if (event.button !== 1 || drag || !layoutReady || !config.value?.enabled || config.value.click_through) return
  event.preventDefault()
  root.value.setPointerCapture(event.pointerId)
  // Windows' native title bar drag expects the left button. Use screen pixels
  // for the middle button so the cursor offset survives a change in DPI.
  const origin = Promise.all([cursorPosition(), win.outerPosition()]).catch(error => {
    console.warn('Could not start subtitle drag', error)
    return null
  })
  drag = { id:event.pointerId, origin, save:true, dirty:false, moved:false }
}

async function moveWindow(state, cursor) {
  const origin = await state.origin
  if (!origin || !state.save) return
  const [pressed, start] = origin
  const x = Math.round(start.x + cursor.x - pressed.x)
  const y = Math.round(start.y + cursor.y - pressed.y)
  const last = state.last || start
  if (last.x === x && last.y === y) return
  await win.setPosition(new PhysicalPosition(x,y))
  state.last = {x,y}
  state.moved = true
}

function scheduleMove(state) {
  if (!state.dirty || state.frame || state.updating || state.finishing) return
  state.frame = requestAnimationFrame(() => {
    state.frame = 0
    state.dirty = false
    state.updating = cursorPosition().then(cursor => moveWindow(state,cursor))
      .catch(error => console.warn('Could not move subtitle window', error))
      .finally(() => {
        state.updating = null
        scheduleMove(state)
      })
  })
}

function moveDrag(event) {
  if (event.pointerId !== drag?.id || drag.finishing) return
  if (!(event.buttons & 4)) {
    finishDrag(event)
    return
  }
  drag.dirty = true
  scheduleMove(drag)
}

function finishDrag(event, save=true) {
  const state = drag
  if (!state || (event && event.pointerId !== state.id)) return
  if (!save) state.save = false
  if (state.finishing) return state.finishing
  cancelAnimationFrame(state.frame)
  const finalCursor = state.dirty && event?.type === 'pointerup' ? cursorPosition() : null
  state.finishing = (async () => {
    try {
      const [, cursor] = await Promise.all([state.updating, finalCursor])
      if (cursor) await moveWindow(state,cursor)
      if (state.moved && state.save) {
        const placement = await movedCaption()
        if (placement && state.save) {
          anchor = placement
          await sendPosition(placement.savedPosition)
        }
      }
    } catch (error) {
      console.warn('Could not finish subtitle drag', error)
    } finally {
      drag = null
      fit()
    }
  })()
  if (root.value.hasPointerCapture(state.id)) root.value.releasePointerCapture(state.id)
  return state.finishing
}
</script>
<template>
<main ref="root" :style="container" @pointerdown="startDrag" @pointermove="moveDrag"
      @pointerup="finishDrag($event)" @pointercancel="finishDrag($event)"
      @lostpointercapture="finishDrag($event)" @auxclick.prevent @contextmenu.prevent>
  <div v-for="(line,i) in lines" :key="i">
    <Transition :css="false" mode="out-in" appear
      @enter="(el,done)=>transition(el,line,true,done)" @leave="(el,done)=>transition(el,line,false,done)">
      <p :key="content[i]" :style="lineStyle(line)" dir="auto">{{content[i]}}</p>
    </Transition>
  </div>
</main>
</template>
<style scoped>
main { width:100%; min-height:30px; display:flex; flex-direction:column; padding:8px 15px; overflow:hidden; cursor:move }
main,p { background-size:100% 100%; background-position:center; background-repeat:no-repeat }
p { line-height:1.4; min-height:1.4em; overflow-wrap:anywhere; white-space:pre-wrap; paint-order:stroke fill; font-weight:500 }
</style>
