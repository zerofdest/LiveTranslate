import test from 'node:test'
import assert from 'node:assert/strict'
import { advanceCaption, captionTiming, captionLines, emptyCaption, createCaptionTimeline } from '../../livetranslate/resources/obs/caption.mjs'

const base = {
  enabled:true, sentences:2, auto_hide_timeout:1,
  translation_length_threshold_1:5, translation_length_threshold_2:10,
  min_display_ms_short:300, min_display_ms_medium:500, min_display_ms_long:800,
  lines:[{type:'original',enabled:true},{type:'primary_translation',enabled:true}],
}
const row = (id, text) => ({id, seq:id, text:String(id), translations:{'':text}})

// Same ordered events and expected rows for the desktop push and OBS snapshot adapters.
for (const key of ['id','seq']) {
  test(key + ': shared timeline holds, replaces pending, hides and clears', () => {
    let now = 0, view, timer
    const timeline = createCaptionTimeline((rows, hidden) => {
      view = {ids:rows.map(row=>row[key]), hidden}
    }, {key, now:()=>now, schedule(fn,ms) { timer={fn,at:now+ms}; return timer },
        cancel() {timer=null}})
    const tick = value => {
      now = value
      if (timer && timer.at <= now) timer.fn()
    }
    const a=row(1,'abcd'), b=row(2,'abcdef'), c=row(3,'🎤123456789')
    const snapshot = rows => timeline.receive(key==='seq' ? rows : rows.slice(-1))
    timeline.configure(base)
    snapshot([a])
    assert.deepEqual(view, {ids:[1],hidden:false})
    tick(100); snapshot([a,b])
    tick(200); snapshot([b,c])
    assert.deepEqual(view.ids,[1])
    tick(300)
    assert.deepEqual(view.ids,[1,3])
    tick(990); timeline.configure({...base,bg_color:'#abcdef'})
    assert.equal(view.hidden,false)
    tick(1300)
    assert.equal(view.hidden,true)
    snapshot([c,row(4,'new')])
    assert.deepEqual(view,{ids:[3,4],hidden:false})
    timeline.clear()
    assert.deepEqual(view,{ids:[],hidden:false})
    assert.equal(timer,null)
  })
}

test('snapshot hydration preserves age, stale snapshots do not extend it',()=>{
  let state=advanceCaption(emptyCaption(),base,1000,[row(1,'one'),row(2,'two')],.8)
  assert.equal(state.shownAt,200)
  assert.equal(captionTiming(state,base,1000).delay,200)
  state=advanceCaption(state,base,1150,[row(2,'stale')],0)
  assert.equal(state.rows.at(-1).translations[''],'two')
  assert.equal(captionTiming(state,base,1200).hidden,true)
})

test('no hold accepts all fresh rows from a coalesced snapshot; config changes release pending',()=>{
  const immediate={...base,min_display_ms_short:0,min_display_ms_medium:0,min_display_ms_long:0}
  let state=advanceCaption(emptyCaption(),base,0,[row(1,'one')])
  state=advanceCaption(state,base,100,[row(2,'two')])
  assert.equal(state.pending.id,2)
  state=advanceCaption(state,immediate,110,[row(2,'two'),row(3,'three')])
  assert.deepEqual(state.rows.map(r=>r.id),[2,3])
  assert.equal(state.pending,null)
  assert.deepEqual(captionLines(state.rows,immediate).map(item=>item.text),['2 | 3','two | three'])
  state=advanceCaption(state,{...base,enabled:false},200)
  assert.deepEqual(state,emptyCaption())
})
