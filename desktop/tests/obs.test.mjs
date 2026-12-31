import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { runInNewContext } from 'node:vm'
import { captionLines, createCaptionTimeline, rgba } from '../../livetranslate/resources/obs/caption.mjs'

const script = readFileSync(new URL('../../livetranslate/resources/obs/overlay.js', import.meta.url), 'utf8').replace(/^import .*?;\n/, '')

// Drive the packaged OBS script with an SSE source and a deterministic clock.
function overlay(options = {}) {
  let now = 0, snapshot
  const timers = new Map(), children = []
  const caption = { style: {}, hidden: true, append: child => children.push(child) }
  const config = {
    enabled: true, sentences: 1, auto_hide_timeout: 1,
    translation_length_threshold_1: 5, translation_length_threshold_2: 35,
    min_display_ms_short: 0, min_display_ms_medium: 0, min_display_ms_long: 0,
    lines: ['original', 'primary_translation'].map(type => ({type, enabled:true})),
    ...options,
  }
  const clock = {now: () => now, schedule(fn, delay) { timers.set(fn, now + delay); return fn }, cancel(fn) { timers.delete(fn) }}
  runInNewContext(script, {
    captionLines, rgba, createCaptionTimeline: (render, options) => createCaptionTimeline(render, {...options, ...clock}),
    document: {
      getElementById: () => caption,
      createElement() { return { style: {}, remove() { children.splice(children.indexOf(this), 1) } } },
    },
    EventSource: class {
      addEventListener(type, callback) { if (type === 'snapshot') snapshot = callback }
    },
    CSS: { escape: value => value }, performance: { now: () => now },
    setTimeout(fn, delay) { timers.set(fn, now + delay); return fn },
    clearTimeout(fn) { timers.delete(fn) },
  })
  return {
    send(rows, age=0, generation=0) { snapshot({data:JSON.stringify({config, rows, age, generation})}) },
    config,
    tick(ms) {
      now += ms
      for (const [fn, at] of [...timers]) {
        if (at <= now && timers.delete(fn)) fn()
      }
    },
    lines: () => caption.hidden ? [] : children.map(c => c.textContent),
  }
}

test('OBS displays complete captions, errors and diagnostics without style changes resetting time', () => {
  const view = overlay({sentences:2})
  const a = {seq:1, text:'一', translations:{'':'[error: timeout]'}}
  const b = {seq:2, text:'二', translations:{'':'two [error: fallback]'}}
  view.send([a, b])
  assert.deepEqual(view.lines(), ['一 | 二', '[error: timeout] | two [error: fallback]'])
  view.tick(900)
  view.config.bg_color = '#abcdef'
  view.send([a,b], .9)
  view.tick(101)
  assert.deepEqual(view.lines(), [])
  view.send([b,{seq:3,text:'三',translations:{'':'three'}}])
  assert.deepEqual(view.lines(), ['二 | 三', 'two [error: fallback] | three'])
})

test('OBS keeps the current caption and replaces only the newest waiting row', () => {
  const view = overlay({min_display_ms_short:500, min_display_ms_medium:800})
  const a = {seq:1,text:'一',translations:{'':'first'}}
  const b = {seq:2,text:'二',translations:{'':'second'}}
  const c = {seq:3,text:'三',translations:{'':'third'}}
  view.send([a])
  view.tick(100)
  view.send([b])
  view.tick(600)
  view.send([c])
  assert.deepEqual(view.lines(), ['一', 'first'])
  view.tick(101)
  assert.deepEqual(view.lines(), ['三', 'third'])
  view.send([], 0, 1)
  view.tick(500)
  assert.deepEqual(view.lines(), [])
  view.send([a], 0, 1)
  assert.deepEqual(view.lines(), ['一', 'first'])
})

test('OBS clears held history when clear and the next caption coalesce in SSE', () => {
  const view = overlay({sentences:2,min_display_ms_short:500})
  view.send([{seq:1,text:'old',translations:{'':'old'}}])
  view.tick(100)
  view.send([{seq:2,text:'new',translations:{'':'new'}}],0,1)
  assert.deepEqual(view.lines(), ['new','new'])
})

test('OBS shows an original-only row once in source-first or translation-only layouts', () => {
  const row = {seq:1, text:'こんにちは',translations:{},original_only:true}
  const both = overlay({lines:[
    {type:'primary_translation',enabled:true},
    {type:'original',enabled:true},
    {type:'translation',lang:'en',enabled:true},
  ]})
  both.send([row])
  assert.deepEqual(both.lines(), ['こんにちは'])
  const primary = overlay({lines:[
    {type:'original',enabled:false},
    {type:'primary_translation',enabled:true},
  ]})
  primary.send([row])
  assert.deepEqual(primary.lines(), ['こんにちは'])
  const extra = overlay({lines:[{type:'translation',lang:'en',enabled:true}]})
  extra.send([row])
  assert.deepEqual(extra.lines(), ['こんにちは'])
})
