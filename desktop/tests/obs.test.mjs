import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { runInNewContext } from 'node:vm'

const script = readFileSync(new URL('../../livetranslate/resources/obs/overlay.js', import.meta.url), 'utf8')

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
  runInNewContext(script, {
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
    send(rows, updates = []) { snapshot({data:JSON.stringify({config, rows, updates, age:0})}) },
    tick(ms) {
      now += ms
      for (const [fn, at] of [...timers]) {
        if (at <= now && timers.delete(fn)) fn()
      }
    },
    lines: () => caption.hidden ? [] : children.map(c => c.textContent),
  }
}

test('OBS displays ASR, late translations, diagnostics and errors in place', () => {
  const view = overlay({sentences:2})
  const a = {seq:1, revision:1, text:'一'}
  const b = {seq:2, revision:2, text:'二'}
  view.send([a, b])
  assert.deepEqual(view.lines(), ['一 | 二'])
  view.tick(900)
  const failed = {...a, revision:3, translations:{'':'[error: timeout]'}}
  view.send([failed, b])
  assert.deepEqual(view.lines(), ['一 | 二', '[error: timeout]'])
  view.tick(101)
  assert.deepEqual(view.lines(), []) // Updating an older row did not postpone auto-hide.
  view.send([failed, {...b, revision:4, translations:{'':'two'}, diagnostics:'[error: fallback]'}])
  assert.deepEqual(view.lines(), ['一 | 二', '[error: timeout] | two [error: fallback]'])
  view.tick(1001)
  assert.deepEqual(view.lines(), [])
})

test('OBS updates held and queued captions without appending duplicates', () => {
  const view = overlay({min_display_ms_short:500, min_display_ms_medium:800})
  const a = {seq:1, revision:1, text:'一'}
  const b = {seq:2, revision:2, text:'二'}
  view.send([a])
  view.tick(100)
  view.send([b])
  assert.deepEqual(view.lines(), ['一'])
  view.send([b], [{...a, revision:3, translations:{'':'first'}}])
  assert.deepEqual(view.lines(), ['一', 'first'])
  view.tick(500)
  view.send([{...b, revision:4, translations:{'':'second'}}])
  assert.deepEqual(view.lines(), ['一', 'first'])
  view.tick(201)
  assert.deepEqual(view.lines(), ['二', 'second'])
  view.send([])
  assert.deepEqual(view.lines(), [])
})
