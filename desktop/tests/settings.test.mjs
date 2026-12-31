import test from 'node:test'
import assert from 'node:assert/strict'
import { assetTarget, bounded, clone, imagePath, maxInterval, modelRecord, parseExtra, probeSettings, targetLanguages } from '../src/settings/fields.js'

test('periodic intervals use the configured VAD frame step up to half Max speech', () => {
  const step = 20
  assert.equal(maxInterval(.04, step), 20)
  assert.equal(maxInterval(.576, step), 280)
  assert.equal(maxInterval(10, step), 5000)
  assert.equal(maxInterval(4, step), 2000)
  assert.equal(maxInterval(4.096, step), 2040)
  assert.equal(bounded(2001, step, maxInterval(5, step), step), 2000)
  assert.equal(bounded(2048, step, maxInterval(5, step), step), 2040)
  assert.equal(bounded(10000, step, maxInterval(1, step), step), 500)
  assert.equal(bounded(0, step, maxInterval(1, step), step), 20)
  for (let ms = 40; ms <= 60000; ms += step) {
    assert.equal(maxInterval(ms / 1000, step), Math.floor(ms / (2 * step)) * step)
  }
  // The helper takes the backend timing metadata instead of embedding its own step.
  assert.equal(maxInterval(1, 40), 480)
})

test('numeric widgets keep negative llama flags and native precision', () => {
  assert.equal(bounded(-10, -2, 100), -2)
  assert.equal(bounded(1.67, -2, 100), 2)
  assert.equal(bounded(.035, .020, 3600, .001), .035)
  assert.equal(bounded(.0001, .020, 3600, .001), .020)
  assert.equal(bounded(.87006, 0, 1, .01), .87)
})

test('draft isolation extends to subtitle lines, prompt profiles and API overrides', () => {
  const stored = { subtitle_mode: { lines: [{ color:'#FFFFFF' }] },
    translation_prompts: { plamo3:'' }, models: [{ overrides:{ seed:123 } }] }
  const draft = clone(stored)
  draft.subtitle_mode.lines[0].color = '#ABABAB'
  draft.translation_prompts.plamo3 = 'context'
  draft.models[0].overrides.seed = 0
  assert.equal(stored.subtitle_mode.lines[0].color, '#FFFFFF')
  assert.equal(stored.translation_prompts.plamo3, '')
  assert.equal(stored.models[0].overrides.seed, 123)
})

test('provider extra body cannot replace the message or streaming protocol', () => {
  assert.equal(parseExtra('  '), null)
  assert.deepEqual(parseExtra('{"thinking":{"type":"disabled"}}'), { thinking: {type:'disabled'} })
  for (const json of ['null','[]','{','1','true','"foo"','{"messages":[]}', '{"stream":false}', '{"stream_options":null}']) {
    assert.throws(() => parseExtra(json), Error)
  }
})

test('API profile tracks explicit zero values and removes stale optional fields', () => {
  const profile = { name:' Foo ', model:' bar ', api_base:' https://example.org/v1 ', api_key:'',
    extra_body: { old:true }, thinking_style:'auto', context_turns:0,
    json_response:false, overrides:{temperature:0,seed:0}, input_price:0, output_price:5 }
  const saved = modelRecord(profile,'custom',' http://127.0.0.1:7890 ', null)
  assert.deepEqual(saved,{ name:'Foo', model:'bar', api_base:'https://example.org/v1', api_key:'',
    context_turns:0, proxy:'http://127.0.0.1:7890', overrides:{temperature:0,seed:0}, output_price:5 })
  assert.equal(modelRecord(profile,'system','',null).proxy, 'system')
  for (const url of ['', ' ', '127.0.0.1:7890', 'ftp://proxy', 'http://', 'https://host:0', 'http://proxy/path']) {
    assert.throws(() => modelRecord(profile,'custom',url,null), /invalid_proxy/)
  }
  for (const url of ['socks5://localhost:1080', 'socks5h://user:pass@localhost:1080', 'https://[::1]:1234']) {
    assert.equal(modelRecord(profile,'custom',url,null).proxy, url)
  }
  for (const api_base of ['file:///test', 'http:host', 'https://', 'http://host:70000', 'api/v1']) {
    assert.throws(() => modelRecord({...profile,api_base},'none','',null), /invalid_api_base/)
  }
  assert.deepEqual(profile.extra_body, {old:true})
})

test('subtitle images inside the install folder remain portable', () => {
  const root = 'D:\\LiveTranslate'
  assert.equal(imagePath('d:\\livetranslate\\data\\字幕.png', root), 'data/字幕.png')
  assert.equal(imagePath('D:/LiveTranslate/demo.jpg', root), 'demo.jpg')
  for (const file of ['C:/backgrounds/pic.png', 'D:/LiveTranslate-backup/demo.png']) {
    assert.equal(imagePath(file, root), file)
  }
})

test('ASR and fixed VAD downloads share a directory and ignore stale VAD selections', () => {
  const meta = {vadModel:'silero+euphon'}
  const settings = {
    crispasr_local: { crispasr_path:'C:/crispasr', model_path:'D:/models', asr_model:'haas-ja-v1.5',
      vad_model:'obsolete' },
    llama_cpp_local: { llama_path:'C:/llama', model_path:'E:/translation', model:'plamo' }
  }
  assert.deepEqual(assetTarget(settings, 'asr', meta), ['D:/models','haas-ja-v1.5'])
  assert.deepEqual(assetTarget(settings, 'vad', meta), ['D:/models','silero+euphon'])
  assert.deepEqual(assetTarget(settings, 'translation', meta), ['E:/translation','plamo'])
  assert.deepEqual(assetTarget(settings, 'crispasr', meta), ['C:/crispasr'])
  settings.crispasr_local.model_path = ''
  assert.deepEqual(assetTarget(settings, 'asr', meta), ['', 'haas-ja-v1.5'])
  assert.deepEqual(assetTarget(settings, 'vad', meta), ['', 'silero+euphon'])
})

test('asset probes use isolated model selections and omit credentials and user text', () => {
  const meta = {vadModel:'V'}
  const current = {
    translation_backend:'llama_cpp_local',
    crispasr_local:{crispasr_path:'asr',model_path:'models',asr_model:'A'},
    llama_cpp_local:{llama_path:'llama',model_path:'models',model:'B'}
  }
  const probe = probeSettings({
    ...current, models:[{api_key:'secret'}], translation_prompts:{plamo3:'private'},
    crispasr_local:{...current.crispasr_local,vad_model:'obsolete'},
    llama_cpp_local:{...current.llama_cpp_local,glossary_path:'private.txt'}
  })
  assert.deepEqual(probe, current)
  probe.crispasr_local.asr_model = 'C'
  probe.llama_cpp_local.model = 'D'
  assert.deepEqual(assetTarget(probe,'asr',meta), ['models','C'])
  assert.deepEqual(assetTarget(probe,'vad',meta), ['models','V'])
  assert.deepEqual(assetTarget(probe,'translation',meta), ['models','D'])
  assert.equal(current.crispasr_local.asr_model, 'A')
  assert.equal(current.llama_cpp_local.model, 'B')
})

test('overlay and subtitle editor use the same target catalog for local and API models', () => {
  const meta = {plamoModels:['PLaMo-3'], plamoTargets:['en','ja'], targets:['en','ja','pl']}
  const settings = {
    translation_backend:'llama_cpp_local', llama_cpp_local:{model:'PLaMo-3'},
    models:[{model:'chat'},{model:'provider/plamo-3-translate'}], active_model:0
  }
  assert.equal(targetLanguages(settings,meta), meta.plamoTargets)
  settings.llama_cpp_local.model = 'Hy-MT3'
  assert.equal(targetLanguages(settings,meta), meta.targets)
  settings.translation_backend = 'openai_compatible'
  assert.equal(targetLanguages(settings,meta), meta.targets)
  settings.active_model = 1
  assert.equal(targetLanguages(settings,meta), meta.plamoTargets)
})
