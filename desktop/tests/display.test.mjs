import { test } from 'node:test'
import assert from 'node:assert/strict'
import { updateRow } from '../src/display.js'
import { holdTime, captionLines, rgba } from '../../livetranslate/resources/obs/caption.mjs'

test('delayed results never attach to another row',()=>{
  const rows=[]
  for(let id=1;id<=120;id++) updateRow(rows,'message',{id,time:'01:23',text:'あ '+id})
  assert.equal(rows.length,50)
  assert.equal(updateRow(rows,'translation',{id:70,text:'old'}),false)
  updateRow(rows,'translation',{id:72,ms:2,text:'譯文'})
  updateRow(rows,'diagnostics',{id:72,text:'warning'})
  assert.equal(rows[1].translated,'譯文')
  assert.equal(rows[1].error,'warning')
  assert.equal(rows[0].translated,null)
})

test('primary and explicit languages never substitute each other',()=>{
  const row={text:'おはよう', translations:{'':'早安',en:'Good morning'}}
  const lines = [
    {type:'original'}, {type:'primary_translation'}, {type:'translation',lang:'en'},
    {type:'translation',lang:'fr'}, {type:'translation'},
  ].map(line => ({...line,enabled:true}))
  assert.deepEqual(captionLines([row],{lines}).map(item => item.text),
    [row.text,'早安','Good morning','',''])
})

test('complete captions keep diagnostics on their own lines exactly once',()=>{
  const row={text:'hello', translations:{'':'你好 [error: fallback]',fr:'[error: timeout]'},
    diagnostics:'[error: fallback]'}
  const lines=[{type:'primary_translation',enabled:true},{type:'translation',lang:'fr',enabled:true}]
  assert.deepEqual(captionLines([row],{lines}).map(item => item.text),
    ['你好 [error: fallback]', '[error: timeout]'])
})

test('timing counts Unicode code points in the longest enabled translation',()=>{
  const row={text:'hello', translations:{'':'🎤A',fr:'abcdef'}}
  const cfg={lines:[{type:'primary_translation',enabled:true},{type:'translation',lang:'fr',enabled:false}],
    translation_length_threshold_1:3, translation_length_threshold_2:6,
    min_display_ms_short:500,min_display_ms_medium:2000,min_display_ms_long:4000}
  assert.equal(holdTime(row,cfg),500)
  row.translations['']='123'
  assert.equal(holdTime(row,cfg),2000)
  cfg.lines[1].enabled=true
  assert.equal(holdTime(row,cfg),4000)
  assert.equal(holdTime(row,{...cfg,min_display_ms_long:0}),0)
  assert.equal(holdTime(null,cfg),0)
})

test('opacity is clamped and invalid colors are ignored',()=>{
  assert.equal(rgba('#aafF00',259),'#aafF00ff')
  assert.equal(rgba('#001234',6),'#00123406')
  assert.equal(rgba('bad',5),'transparent')
})


test('same-language original-only rows appear once, including translation-only layouts',()=>{
  const row={text:'こんにちは', translations:{}, original_only:true}
  const original={type:'original',enabled:true}
  const primary={type:'primary_translation',enabled:true}
  const extra={type:'translation',lang:'en',enabled:true}
  const lines=[extra, primary, original]
  const text=()=>captionLines([row],{lines}).map(item => item.text)
  assert.deepEqual(text(),['','','こんにちは'])
  original.enabled=false
  assert.deepEqual(text(),['','こんにちは'])
  primary.enabled=false
  assert.deepEqual(text(),['こんにちは'])
  extra.enabled=false
  assert.deepEqual(text(),[])
})
