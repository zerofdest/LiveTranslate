import { test } from 'node:test'
import assert from 'node:assert/strict'
import { holdTime, lineText, rgba, transcript, updateRow } from '../src/display.js'

test('delayed results never attach to another row and diagnostics stay out of exports',()=>{
  const rows=[]
  for(let id=1;id<=120;id++) updateRow(rows,'message',{id,time:'01:23',text:'あ '+id})
  assert.equal(rows.length,50)
  assert.equal(updateRow(rows,'translation',{id:70,text:'old'}),false)
  updateRow(rows,'translation',{id:72,ms:2,text:'譯文'})
  updateRow(rows,'diagnostics',{id:72,text:'warning'})
  assert.equal(transcript(rows.slice(0,2),'both'),'[01:23] あ 71\n\n[01:23] あ 72\n  -> 譯文\n')
  assert.equal(transcript(rows,'translation'),'[01:23] 譯文\n')
  assert.doesNotMatch(transcript(rows,'original'),/warning|譯文/)
})

test('primary and explicit languages never substitute each other',()=>{
  const row={text:'おはよう', translations:{'':'早安',en:'Good morning'}}
  assert.equal(lineText(row,{type:'original'}),row.text)
  assert.equal(lineText(row,{type:'primary_translation'}),'早安')
  assert.equal(lineText(row,{type:'translation',lang:'en'}),'Good morning')
  assert.equal(lineText(row,{type:'translation',lang:'fr'}),'')
  assert.equal(lineText(row,{type:'translation'}),'')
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
