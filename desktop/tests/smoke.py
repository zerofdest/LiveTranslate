"""Optional Chromium integration test. Run after npm run build, from project root.
Native windows, launcher acknowledgements, device enumeration and model inference are simulated.
"""
import functools
import http.server
import os
from pathlib import Path
import sys
import tempfile
import threading
from copy import deepcopy
from unittest.mock import Mock, patch

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from livetranslate.desktop import host, runtime, setup
from livetranslate.config import settings as store
from livetranslate.config.defaults import STARTUP_CONFIG
from livetranslate import i18n
from livetranslate.assets import VAD_DEFAULT


class Static(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


SHIM = """
const label=LABEL
const events=new Map(), callbacks=[], calls=window.calls=[]
window.signal=(name,payload)=>{for (const f of events.get(name)||[]) f({event:name,payload})}
window.backend=(event,data)=>signal('backend-'+label,{event,data})
const screenData={position:{x:0,y:0},size:{width:1920,height:1080},scaleFactor:1}
const monitor={...screenData,workArea:screenData}
const second={position:{x:1920,y:0},size:{width:2560,height:1440},scaleFactor:1.5}
const wideMonitor={...second,workArea:second}
let windowPosition={x:0,y:0}
window.__TAURI_INTERNALS__={
 metadata:{currentWindow:{label},currentWebview:{label}},
 transformCallback(fn){return callbacks.push(fn)-1},
 async invoke(cmd,p) {
   calls.push({cmd,p})
   if(cmd==='plugin:event|listen') {
     const list=events.get(p.event)||[]
     list.push(callbacks[p.handler])
     events.set(p.event,list)
     return p.handler
   }
   if(cmd==='request') {
     const {result,changes,error}=await dispatch(p.method,p.params)
     changes.forEach(msg=>signal('backend-'+label,msg))
     signal('backend-'+label,{id:p.id,result,error})
   }
   if(cmd==='plugin:window|available_monitors') return [monitor,wideMonitor]
   if(cmd==='plugin:window|primary_monitor') return monitor
   if(cmd==='plugin:window|cursor_position') return window.testCursor
   if(cmd==='plugin:window|outer_position') return windowPosition
   if(cmd==='plugin:window|set_position') windowPosition=p.value.toJSON().Physical
   if(cmd==='plugin:window|is_visible') return true
   if(cmd==='plugin:window|is_minimized'||cmd==='plugin:window|is_maximized') return false
   return null
 }
}
"""


def acknowledge(action, **payload):
    assert action == "commit"
    return {"revision": payload["revision"]}


@patch.object(runtime, "managed_request", acknowledge)
def run(url, browser, tmp):
    errors = []
    store.SETTINGS_FILE = Path(tmp) / 'settings.json'
    i18n.set_lang("zh_TW")
    engine = host.Desktop()
    engine.setup = False
    app = runtime.Runtime(deepcopy(STARTUP_CONFIG), {
        'ui_lang': 'zh_TW', 'ui_font_family': 'Georgia', 'asr_language': 'ja', 'target_language': 'zh-hant',
        'crispasr_local': {'periodic_asr': True},
        'llama_cpp_local': {'parallel': 1, 'ctx_size': 768},
        'subtitle_mode': {'enabled': True, 'sentences': 4, 'auto_hide_timeout': 0, 'window_width': 900},
    }, None, None, Mock(), engine.emit)
    app.start = Mock()
    app.service._glossary_path = Path(tmp) / "glossary_index.json"
    engine.runtime = app

    def open_view(name, width, height):
        def dispatch(method, params):
            try:
                if method == 'devices':
                    return {'result': {'inputs':['Test microphone'],'outputs':['Test speakers']}, 'changes':[]}
                result = engine.dispatch(name, method, params)
                changes = list(engine.out.queue)
                engine.out.queue.clear()
                return {'result':result, 'changes':changes}
            except Exception as err:
                errors.append(str(err))
                return {'error':str(err),'changes':[]}
        p = browser.new_page(viewport={'width':width,'height':height})
        p.set_default_timeout(4000)
        p.on('pageerror',lambda err:errors.append(str(err)))
        p.on('console',lambda ev:errors.append(ev.text) if ev.type=='error' else None)
        p.expose_function('dispatch', dispatch)
        p.add_init_script(SHIM.replace("LABEL", repr(name)))
        p.goto(url)
        return p

    def font_requests(page):
        return page.evaluate("calls.filter(c=>c.p?.method==='fonts').length")

    def font(locator):
        return locator.evaluate("el=>getComputedStyle(el).fontFamily").split(',')[0].strip(" \"'")

    def shot(page, name):
        if target := os.environ.get("SMOKE_SHOTS"):
            page.screenshot(path=str(Path(target)/(name+'.png')))

    main = open_view('main',620,500)
    main.wait_for_function("calls.some(x=>x.p?.method==='ready')")
    main.wait_for_timeout(120)
    assert app.start.call_count == 1, errors
    assert font_requests(main) == 0
    assert font(main.locator('.brand')) == 'Georgia'
    assert font(main.locator('.selection label span').first) == 'Georgia'
    assert font(main.locator('.selection select').first) == 'Georgia'
    assert font(main.locator('.selection .model select').first) == 'Segoe UI'
    assert font(main.locator('.empty p')) == 'Georgia'

    def tray():
        return main.evaluate("calls.findLast(c=>c.cmd==='tray_choices').p")

    labels = main.evaluate("calls.findLast(c=>c.cmd==='tray_labels').p.labels")
    assert set(labels) == {'settings','logs','subtitle','source','target','asr','models','ui','glossary','restart','quit'}
    assert labels['restart'] == i18n.t('restart')
    assert main.locator('.top button').evaluate_all(
        "buttons=>buttons.slice(-3).map(button=>button.title)"
    ) == [i18n.t('restart'), i18n.t('hide'), i18n.t('quit')]
    # The browser shim records the native command but does not exit the app.
    main.get_by_role('button', name=i18n.t('restart'), exact=True).click()
    main.wait_for_function("calls.some(c=>c.cmd==='restart_app')")
    assert all(not name.startswith((' ', '✓')) for name in labels.values())
    menu = tray()
    assert menu['subtitle'] is True and set(menu['choices']) == {'source','target','asr','translation','ui'}
    for options in menu['choices'].values():
        assert sum(checked for _, _, checked in options) == 1
        for value, name, checked in options:
            assert isinstance(value, str) and not name.startswith((' ', '✓')) and isinstance(checked, bool)

    main.evaluate("""status => {
       backend('status',{text:status})
       backend('monitor',{rms:.08,mic:.025,vad:{threshold:.5,neg_threshold:.35,probability:.75,status:'SPEECH'}})
       backend('resources',{cpu:6,rss:337})
       backend('stats',{asr:2,translated:2,prompt:85,completion:26})
       backend('message',{id:1,language:'ja',time:'10:27:05',text:'音声、ちゃんと聞こえてる？',asrMs:115})
       backend('translation',{id:1,text:'聲音聽得清楚嗎？',ms:90})
       backend('message',{id:2,language:'ja',time:'10:27:08',text:'今日はみんなで新しいマップを見に行こう。',asrMs:109})
       backend('translation',{id:2,text:'今天大家一起去看看新地圖吧。',ms:132})
       backend('log',{time:'10:27:08',level:'INFO',text:'ready'})
    }""", i18n.t('crispasr_connected'))
    main.wait_for_selector('article .tl')
    check_status(main)
    assert font(main.locator('.meter-label').first) == 'Georgia'
    assert font(main.locator('.meter-value').first) == 'Consolas'
    assert font(main.locator('.stats > span').first) == 'Georgia'
    assert font(main.locator('.stats b').first) == 'Consolas'
    assert font(main.locator('.vad-model')) == 'Segoe UI'
    assert main.locator('.vad-model').inner_text() == VAD_DEFAULT
    assert font(main.locator('.meta time').first) == 'Consolas'
    assert font(main.locator('.meta > span').first) == 'Georgia'
    assert font(main.locator('.orig').first) == app.settings()['style']['original_font_family']
    assert font(main.locator('.tl').first) == app.settings()['style']['translation_font_family']
    # A settings update changes fixed copy without affecting data and captions.
    changed = {**app.settings(), 'ui_font_family':'Arial'}
    main.evaluate("s=>backend('settings',s)", changed)
    assert font(main.locator('.meter-label').first) == 'Arial'
    assert font(main.locator('.meta time').first) == 'Consolas'
    assert font(main.locator('.orig').first) == app.settings()['style']['original_font_family']
    main.evaluate("s=>backend('settings',s)", app.settings())
    assert font(main.locator('.meter-label').first) == 'Georgia'
    shot(main,'main')
    assert main.locator('article').count()==2
    main.locator('select').nth(1).select_option('en')
    main.wait_for_function("document.querySelectorAll('select')[1].value==='en'")
    assert app.settings()['target_language']=='en'
    main.wait_for_function("calls.findLast(c=>c.cmd==='tray_choices').p.choices.target.some(r=>r[0]==='en' && r[2])")
    assert [value for value, _, checked in tray()['choices']['target'] if checked] == ['en']
    main.evaluate("signal('native','logs')")
    main.wait_for_selector('.logs .INFO')
    assert font(main.locator('.logs header b')) == 'Georgia'
    assert font(main.locator('.logs .INFO')) == 'Consolas'
    main.evaluate("signal('native','logs')")
    main.wait_for_selector('.meters')
    assert '40%' in main.locator('.meters').inner_text()
    assert '337 MB' in main.locator('.stats').inner_text()
    main.evaluate("signal('native','through')")
    main.wait_for_function("calls.some(x=>x.cmd==='overlay_through' && x.p.enabled && x.p.header>40)")
    main.evaluate("signal('native','show')")
    main.wait_for_function("calls.some(x=>x.cmd==='overlay_through' && !x.p.enabled)")
    main.evaluate("backend('deviceError',{device:'mic_device',text:'Missing USB microphone'})")
    main.get_by_text('Missing USB microphone').wait_for()
    assert font(main.locator('[role=dialog] p span')) == 'Segoe UI'
    assert font(main.locator('[role=dialog] button')) == 'Georgia'
    main.wait_for_function("calls.some(x=>x.cmd==='open_window' && x.p.label==='settings')")
    main.evaluate("signal('editor-visibility',true)")
    main.wait_for_function("calls.some(x=>x.p?.event==='editor-intent' && x.p.payload.device==='mic_device')")
    main.locator('[role=dialog] button').click()
    main.evaluate("signal('editor-visibility',false)")
    main.evaluate("backend('configStatus',{written:0,acknowledged:0,running:null,failed:true})")
    main.wait_for_function("calls.filter(c=>c.cmd==='open_window' && c.p.label==='settings').length===2")
    assert font_requests(main) == 0
    main.set_viewport_size({'width':390, 'height':260})
    main.wait_for_timeout(80)
    shot(main,'small')
    check_status(main)
    main.evaluate("backend('monitor',{rms:.08,mic:null,vad:{threshold:.5,neg_threshold:.35,probability:.75,status:'SPEECH'}})")
    assert main.locator('.meters > div').count() == 2
    check_status(main)
    main.evaluate("""() => {
      for(let id=3;id<=203;id++) backend('message',{id,text:'<i>ASR</i>',asrMs:1})
      backend('translation',{id:1,text:'discarded'})
      backend('translation',{id:203,text:'last'})
    }""")
    assert main.locator('article').count()==50
    assert main.locator('article .orig i').count()==0
    assert main.locator('article .tl').all_text_contents()==['last']
    main.evaluate("signal('native','clear')")
    main.wait_for_selector('.empty')
    sub=open_view('subtitle',900,180)
    sub.wait_for_selector('main p')
    sub.wait_for_function("calls.some(x=>x.cmd==='plugin:window|set_size')")
    sub.evaluate("backend('subtitle',{id:1,text:'原文',translations:{'':'[error: timeout]'}})")
    sub.get_by_text('[error: timeout]').wait_for()
    sub.evaluate("backend('subtitle',{id:2,text:'テスト',translations:{'':'A live subtitle'}})")
    sub.get_by_text('A live subtitle').wait_for()
    assert sub.locator('p').all_text_contents() == ['テスト', 'A live subtitle']
    assert font(sub.locator('main p').first) == app.settings()['subtitle_mode']['lines'][0]['font_family']
    shot(sub,'sub')
    test_subtitle_drag(sub, main, app)
    main.close()
    app.handle('patch', {'changes': {'subtitle_mode': {'auto_hide_timeout': 1}}})
    sub.evaluate("s=>backend('settings',s)", app.settings())
    sub.wait_for_function("getComputedStyle(document.querySelector('main')).visibility==='hidden'")
    sub.evaluate("backend('clear',{})")
    assert sub.locator('p').all_text_contents() == ['', '']
    assert font_requests(sub) == 0
    sub.close()
    check_style_tabs(open_view)
    settings=open_view('settings',1040,740)
    settings.wait_for_selector('.editor')
    settings.wait_for_timeout(300)
    shot(settings,'settings')
    # Any editor mount, including automatic recovery, probes once before interaction.
    assert font_requests(settings) == 1
    assert font(settings.locator('nav button').first) == 'Georgia'
    assert font(settings.locator('.font-field label').first) == 'Georgia'
    assert font(settings.locator('.font-picker input').first) == 'Segoe UI'
    assert font(settings.locator('#asr-model')) == 'Segoe UI'
    assert font(settings.locator('#dir-asr')) == 'Segoe UI'
    assert font(settings.locator('.number-field input').first) == 'Segoe UI'
    assert font(settings.locator('.number-field > span').first) == 'Georgia'
    audio = settings.locator('#audio_device')
    audio.select_option(label='Test speakers')
    assert font(audio) == 'Segoe UI'
    audio.select_option(label=i18n.t('system_default'))
    assert font(audio) == 'Georgia'
    settings.locator('.font-picker input').first.click()
    option = settings.get_by_role('option', name='Arial', exact=True)
    assert font(option.locator('span')) == 'Segoe UI'
    settings.locator('.font-picker input').first.press('Escape')
    # Both download dialogs use the single editable ASR/VAD folder; cancel
    # without fetching any model files.
    assert settings.locator('#vad-model').input_value() == VAD_DEFAULT
    shared_path = settings.locator('#dir-asr')
    assert shared_path.count() == 1 and settings.locator('#dir-vad').count() == 0
    assert settings.locator('#asset-model-path .path-row button').count() == 2
    original_path = shared_path.input_value()
    model_folder = str(Path(tmp) / 'shared-models')
    shared_path.fill(model_folder)
    shared_path.press('Tab')
    for group in ('asr', 'vad'):
        button = settings.locator(f'#asset-{group} .path-row button')
        assert button.count() == 1
        button.click()
        download_dialog = settings.locator('dialog[open]')
        download_dialog.wait_for()
        assert model_folder in download_dialog.locator('code').inner_text()
        assert font(download_dialog.locator('h3')) == 'Georgia'
        assert font(download_dialog.locator('code')) == 'Georgia'
        assert font(download_dialog.locator('code span')) == 'Segoe UI'
        if group == 'vad':
            assert 'ggml-silero-v6.3.0.bin' in download_dialog.inner_text()
            assert 'euphon-vad-r-q8_0.gguf' in download_dialog.inner_text()
        download_dialog.locator('.actions button').first.click()
        download_dialog.wait_for(state='hidden')
    shared_path.fill(original_path)
    shared_path.press('Tab')
    settings.evaluate("signal('editor-intent',{language:'ja'})")
    settings.wait_for_function("document.querySelectorAll('.editor select')[2].value==='ja'")
    assert app.settings()['ui_lang']=='zh_TW'
    settings.locator('nav button').nth(1).click()
    settings.wait_for_timeout(160)
    shot(settings,'translation')
    enabled = settings.locator('#max-translate-enabled')
    limit = settings.locator('#max-translate-time')
    update = settings.locator('#update-translate-time')
    slots = settings.locator('#llama-parallel')
    ctx = settings.locator('#llama-ctx-size')
    assert enabled.is_checked() and limit.is_enabled() and update.is_disabled()
    assert slots.input_value() == '1' and ctx.input_value() == '768'
    enabled.uncheck()
    assert limit.is_disabled() and ctx.input_value() == '768'
    enabled.click()
    popup = settings.locator('.mask [role=dialog]')
    popup.wait_for()
    popup.locator('button').first.click()
    popup.wait_for(state='hidden')
    assert not enabled.is_checked()
    assert slots.input_value() == '1' and ctx.input_value() == '768'
    # Edit the server parameters independently in the draft.
    slots.fill('2')
    slots.press('Tab')
    ctx.fill('1536')
    ctx.press('Tab')
    enabled.check()
    assert slots.input_value() == '2' and ctx.input_value() == '1536'
    slots.fill('1')
    slots.press('Tab')
    assert slots.input_value() == '1' and ctx.input_value() == '1536'
    limit.fill('450')
    limit.press('Tab')
    model = settings.locator('select.font-system').first
    old_model = model.input_value()
    model.select_option(index=1)
    assert limit.input_value() == ''
    limit.fill('300')
    limit.press('Tab')
    model.select_option(old_model)
    assert limit.input_value() == '450'
    shot(settings, 'translation-limit')
    assert slots.input_value() == '1' and ctx.input_value() == '1536'
    assert app.settings()['llama_cpp_local']['ctx_size'] == 768  # draft only
    ctx.fill('768')
    ctx.press('Tab')
    assert font(settings.locator('textarea')) == 'Consolas'
    assert font(settings.locator('h2')) == 'Georgia'
    assert settings.locator('#hide-same-language-subtitles').is_checked()
    settings.locator('#hide-same-language-subtitles').uncheck()
    assert app.settings()['hide_same_language_subtitles'] is True  # draft only
    settings.evaluate("signal('editor-intent',{device:'mic_device'})")
    settings.wait_for_function("document.activeElement.id==='mic_device'")
    settings.locator('nav button').nth(3).click()
    sentences = settings.locator('#subtitle-sentences')
    assert sentences.is_disabled() and sentences.input_value() == '1'
    settings.locator('nav button').first.click()
    settings.locator('.editor input[type=checkbox]').first.uncheck()
    settings.locator('nav button').nth(3).click()
    assert sentences.is_enabled() and sentences.input_value() == '4'
    assert font_requests(settings) == 1
    settings.evaluate("signal('native','close-settings')")
    settings.wait_for_selector('.editor',state='detached')
    settings.evaluate("signal('native','open-settings')")
    settings.wait_for_selector('.editor')
    assert font_requests(settings) == 2
    check_font_pickers(settings)
    assert font_requests(settings) == 2
    # Failed starts offer a deliberate restart, while normal saves display
    # the three revisions independently.
    settings.evaluate("backend('configStatus',{written:4,acknowledged:3,running:2,failed:false})")
    assert '已寫入 #4' in settings.locator('.revisions').inner_text()
    assert '啟動器已確認 #3' in settings.locator('.revisions').inner_text()
    assert '執行中 #2' in settings.locator('.revisions').inner_text()
    settings.evaluate("backend('configStatus',{written:4,acknowledged:3,running:null,failed:true})")
    settings.get_by_text('儲存並重新啟動').wait_for()
    settings.evaluate("backend('configStatus',{written:4,acknowledged:4,running:4,failed:false})")
    settings.locator('nav button').nth(1).click()
    backend = settings.locator('.editor .fields select').first
    backend.select_option('openai_compatible')
    settings.locator('.model-list .choice').first.dblclick()
    dialog = settings.locator('dialog[open]')
    dialog.locator('select').first.select_option('custom')
    proxy = dialog.locator('[placeholder="http://127.0.0.1:7890"]')
    proxy.fill('ftp://proxy')
    dialog.locator('[type=submit]').click()
    dialog.get_by_text(i18n.t('invalid_proxy')).wait_for()
    assert not settings.evaluate("calls.some(x=>x.p?.method==='commit')")
    dialog.locator('button[type=button]').click()
    backend.select_option('llama_cpp_local')
    assert settings.locator('#hide-same-language-subtitles').is_checked()  # previous draft was cancelled
    settings.locator('#hide-same-language-subtitles').uncheck()

    source = Path(tmp) / 'terms.txt'
    source.write_text('invalid', encoding='utf-8')
    settings.locator('#glossary').fill(str(source))
    before = store.SETTINGS_FILE.read_bytes()
    with patch.object(host.editor, 'validate', return_value={}), patch.object(host.editor, 'open_path') as edit:
        edit.return_value = True
        confirm = settings.locator('.editor-footer .primary')
        confirm.click()
        popup = settings.locator('.mask [role=dialog]')
        popup.wait_for()
        assert popup.locator('button').count() == 2
        popup.get_by_text('編輯術語表').click()
        settings.wait_for_function("calls.some(x=>x.p?.params?.kind==='editGlossary')")
        edit.assert_called_once_with(path=str(source), kind='editGlossary')
        assert before == store.SETTINGS_FILE.read_bytes()
        assert settings.locator('#glossary').input_value() == str(source)
        confirm.click()
        popup.get_by_text('停用術語表').click()
        settings.wait_for_selector('.editor', state='detached')
    assert app.settings()['llama_cpp_local']['glossary_path'] == ''
    saved = app.settings()
    assert saved['hide_same_language_subtitles'] is False
    assert saved['ui_font_family'] == 'Arial'
    assert saved['style']['original_font_family'] == 'Consolas'
    assert saved['style']['translation_font_family'] == 'Yu Gothic UI'
    assert [line['font_family'] for line in saved['subtitle_mode']['lines']] == ['Arial', '測試字型']
    assert source.read_text(encoding='utf-8') == 'invalid'
    settings.close()
    check_update_time(open_view, engine)
    check_update_time(open_view, engine, enabled=False)
    check_enable_requires_restart(open_view, engine)
    engine.setup=True
    engine.runtime=setup.Setup()
    first=open_view('main',1040,740)
    first.wait_for_selector('.routes')
    shot(first,'first')
    assert font_requests(first) == 0
    from livetranslate.config.first_run import Hardware
    with patch.object(setup, 'detect_hardware', return_value=Hardware((13, 3), 4096)):
        first.locator('.routes button').first.click()
        first.wait_for_selector('fieldset input[type=radio]')
        assert 'cu135' in first.locator('main.start').inner_text()
        assert first.locator('.actions .primary').is_disabled()
        parallel = first.locator('select[name=parallel]')
        assert parallel.input_value() == '4'
        assert parallel.locator('option').count() == 7
        parallel.select_option('2')
        assert parallel.input_value() == '2'
        first.locator('input[value=japanese]').check()
        assert first.locator('.actions .primary').is_enabled()
        # Keep the simulated transfer open until cancellation and check the per-file meters.
        first.evaluate('''() => {
          const invoke = window.__TAURI_INTERNALS__.invoke
          window.__TAURI_INTERNALS__.invoke = (cmd,p) => {
            if (cmd==='request' && p.method==='install') {
              window.pendingInstall = p
              backend('progress', {items:[
                {title:'llama.zip',percent:42,phase:'downloading'},
                {title:'cudart.zip',percent:100,phase:'staged'}
              ],reused:[{engine:'CrispASR',path:'A/test'}]})
              return Promise.resolve()
            }
            return invoke(cmd,p)
          }
        }''')
        first.locator('.actions .primary').click()
        first.wait_for_selector('.meter')
        assert first.evaluate('pendingInstall.params') == {'parallel':2,'mode':'japanese'}
        assert first.locator('.meter progress').count() == 2
        assert '42%' in first.locator('.meter').first.inner_text()
        assert 'A/test' in first.locator('.reuse').inner_text()
        first.locator('.dialog button').click()
        first.wait_for_function("calls.some(x=>x.p?.method==='cancel')")
        first.evaluate("signal('backend-main',{id:pendingInstall.id,result:{cancelled:true}})")
        first.wait_for_selector('.dialog', state='hidden')
        first.locator('input[value=multilingual]').check()
        first.locator('.actions button').first.click()
    first.locator('.routes button').last.click()
    first.wait_for_selector('.editor')
    assert font_requests(first) == 1
    first.locator('.font-picker input').click()
    first.get_by_role('listbox').get_by_role('option', name='Arial', exact=True).click()
    first.locator('.editor-footer .buttons button').first.click()
    first.wait_for_selector('.routes')
    first.close()
    app.close()
    assert not errors,errors
    print('PASS · bootstrap, overlay, 203 rows, hot edit, logs, subtitle drag, settings, font pickers, proxy validation, glossary recovery, setup')


def check_update_time(open_view, engine, enabled=True):
    # Simulate a running model with an existing limit and a fresh 333 ms result.
    from livetranslate.assets import PLAMO_MODEL
    timer = Mock(timed_translation=Mock(return_value=("ok", 333.0)))
    saved = {'llama_cpp_local': {'max_translate_time_enabled': enabled, 'parallel': 2,
                                 'max_translate_time_by_model': {PLAMO_MODEL: 200}}}
    finished = threading.Event()

    def emit(event, data):
        engine.emit(event, data)
        if event == 'configStatus' and not data.get('calibrating'):
            finished.set()

    app = runtime.Runtime(STARTUP_CONFIG, saved, None, None, Mock(), emit)
    app._running_revision = 0
    engine.runtime = app
    page = open_view('settings', 700, 740)
    page.locator('nav button').nth(1).click()
    update = page.locator('#update-translate-time')
    assert update.is_enabled() == enabled
    assert page.locator('#max-translate-time').input_value() == '200'
    page.locator('#glossary').fill('unsaved')
    with patch.dict(sys.modules, {'livetranslate.pipeline.controller': timer}), patch(
            'livetranslate.translation.translator.Translator.translate', return_value='first'), patch.object(
            runtime, 'managed_request', side_effect=lambda action, **params: (
                dict(pipeline_ready=True, pipeline_failed=False, translation_ready=True, translation_failed=False)
                if action == 'startup_status' else acknowledge(action, **params))):
        if enabled:
            update.click()
        else:
            page.locator('#max-translate-enabled').check()
        page.wait_for_function("calls.some(c=>c.p?.method==='updateTranslateTime')")
        assert finished.wait(3)
        # The smoke bridge normally drains only on RPC. Drain background events too.
        page.evaluate("messages=>messages.forEach(msg=>signal('backend-settings', msg))", list(engine.out.queue))
        engine.out.queue.clear()
        page.wait_for_function("document.querySelector('#max-translate-time').value === '350'")
    assert page.locator('#glossary').input_value() == 'unsaved'
    assert app.settings()['llama_cpp_local']['glossary_path'] == ''
    assert app.settings()['llama_cpp_local']['max_translate_time_enabled'] == enabled
    assert update.is_enabled()
    assert timer.timed_translation.call_count == 1
    page.close()
    app.close()


def check_enable_requires_restart(open_view, engine):
    from livetranslate.assets import PLAMO_MODEL
    saved = {'llama_cpp_local': {'max_translate_time_enabled': False, 'parallel': 1,
                                 'ctx_size': 768,
                                 'max_translate_time_by_model': {PLAMO_MODEL: 200}}}
    app = runtime.Runtime(STARTUP_CONFIG, saved, None, None, Mock(), engine.emit)
    app._running_revision = 0
    engine.runtime = app
    page = open_view('settings', 700, 740)
    page.locator('nav button').nth(1).click()
    enabled = page.locator('#max-translate-enabled')
    page.locator('#hide-same-language-subtitles').uncheck()
    enabled.click()
    popup = page.locator('.mask [role=dialog]')
    popup.wait_for()
    popup.locator('button').first.click()
    popup.wait_for(state='hidden')
    assert not enabled.is_checked()
    assert page.locator('#llama-parallel').input_value() == '1'
    assert page.locator('#llama-ctx-size').input_value() == '768'
    assert app.settings()['hide_same_language_subtitles'] is True
    assert not page.evaluate("calls.some(c=>c.p?.method==='commit')")
    enabled.click()
    popup.wait_for()
    with patch.object(host.editor, 'validate', return_value={}):
        popup.locator('.primary').click()
        page.wait_for_function("calls.some(c=>c.cmd==='exit_app')")
    local = app.settings()['llama_cpp_local']
    assert local['max_translate_time_enabled']
    assert (local['parallel'], local['ctx_size']) == (2, 1536)
    assert local['max_translate_time_by_model'].get(PLAMO_MODEL) is None
    assert app.settings()['hide_same_language_subtitles'] is False
    assert not page.evaluate("calls.some(c=>c.p?.method==='updateTranslateTime')")
    page.close()
    app.close()


def check_status(page):
    assert page.locator('.status i.ready').is_visible()
    status = page.locator('.status')
    asr = status.get_by_text('CrispASR', exact=True).bounding_box()
    model = status.get_by_text('silero+euphon', exact=True).bounding_box()
    vad = page.locator('.vad-meter').bounding_box()
    clear = page.locator('.status button').bounding_box()
    assert abs(asr['y'] - model['y']) < 1
    assert abs(model['x'] - vad['x']) < 1
    assert model['y'] + model['height'] < vad['y']
    assert model['x'] + model['width'] <= clear['x']


def check_font_pickers(page):
    fields = page.locator('.font-picker input[role=combobox]')
    menu = page.get_by_role('listbox')

    def choose(name):
        menu.get_by_role('option', name=name, exact=True).click()
        menu.wait_for(state='hidden')

    # A prefilled name must not filter the list until the user types.
    original = fields.input_value()
    assert original
    fields.click()
    menu.get_by_role('option', name='Arial', exact=True).wait_for()
    menu.get_by_role('option', name='Consolas', exact=True).wait_for()
    fields.fill('aRiA')
    menu.get_by_role('option', name='Arial', exact=True).wait_for()
    assert menu.get_by_role('option', name='Consolas', exact=True).count() == 0
    fields.press('Escape')
    menu.wait_for(state='hidden')
    assert fields.input_value() == original
    fields.click()
    page.keyboard.type('cOnSoLaS')
    fields.press('Enter')
    assert fields.input_value() == 'Consolas'
    page.locator('.font-picker button').click()
    choose('Arial')

    page.locator('nav button').nth(2).click()
    fields.first.click()
    choose('Consolas')
    assert page.locator('.editor select').first.input_value() == 'custom'
    fields.last.press('ArrowDown')
    choose('Yu Gothic UI')

    page.locator('nav button').nth(3).click()
    fields.click()
    choose('Arial')
    layers = page.locator('.layers button')
    layers.nth(1).click()
    fields.fill('  測試字型  ')
    layers.first.click()
    assert fields.input_value() == 'Arial'
    layers.nth(1).click()
    assert fields.input_value() == '測試字型'


def check_style_tabs(open_view):
    lang = i18n.get_lang()
    titles = {'en': 'Overlay Style', 'zh': '悬浮窗样式', 'zh_TW': '浮動視窗樣式', 'ja': 'オーバーレイのスタイル'}
    try:
        for locale, title in titles.items():
            i18n.set_lang(locale)
            assert i18n.t('crispasr_connected') == 'CrispASR'
            view = open_view('settings', 1040, 740)
            view.get_by_role('button', name=title, exact=True).click()
            view.get_by_role('heading', name=title, exact=True).wait_for()
            for width in (1040, 700):
                view.set_viewport_size({'width': width, 'height': 740})
                assert view.locator('nav').evaluate('nav => nav.scrollWidth <= nav.clientWidth')
            view.close()
    finally:
        i18n.set_lang(lang)


def test_subtitle_drag(sub, main, app):
    sub.evaluate("""() => {
        window.positionWrites = () => calls.filter(x=>x.cmd==='plugin:window|set_position')
            .map(x=>x.p.value.toJSON().Physical)
        window.savedPositions = () => calls.filter(x=>x.cmd==='plugin:event|emit_to'
            && x.p.event==='position').map(x=>x.p.payload)
    }""")
    start = sub.evaluate("positionWrites().at(-1)")
    sub.evaluate("({x,y})=>window.testCursor={x:x+50,y:y+20}", start)
    sub.mouse.click(50, 20)
    assert sub.evaluate("!calls.some(x=>x.cmd==='plugin:window|cursor_position')")

    sub.mouse.move(50, 20)
    sub.mouse.down(button='middle')
    sub.wait_for_function("calls.some(x=>x.cmd==='plugin:window|cursor_position')")
    sub.evaluate("({x,y})=>window.testCursor={x:x+90,y:y+40}", start)
    sub.mouse.move(90, 40)
    sub.wait_for_function(
        "pos=>positionWrites().at(-1).x===pos.x+40 && positionWrites().at(-1).y===pos.y+20",
        arg=start,
    )
    sub.wait_for_timeout(600)
    assert sub.evaluate("savedPositions().length") == 0

    # Captured pointer events continue outside the caption. Move the dragged
    # window to a second monitor, then verify one logical position on release.
    sub.evaluate("window.testCursor={x:2270,y:320}")
    sub.mouse.move(180, 130)
    sub.wait_for_function("positionWrites().at(-1).x===2220 && positionWrites().at(-1).y===300")
    sub.mouse.up(button='middle')
    sub.wait_for_function("savedPositions().length===1")
    position = sub.evaluate("savedPositions()[0]")
    assert position == {'x': 2120, 'y': 200}
    main.evaluate("position=>signal('position',position)", position)
    main.wait_for_function("calls.some(x=>x.p?.params?.changes?.subtitle_mode?.window_x===2120)")
    assert app.settings()['subtitle_mode']['window_x'] == 2120

    # A middle click without movement does not save a position.
    sub.mouse.click(50, 20, button='middle')
    assert sub.evaluate("savedPositions().length") == 1
    app.handle('patch', {'changes': {'subtitle_mode': {'click_through': True}}})
    sub.evaluate("s=>backend('settings',s)", app.settings())
    sub.wait_for_function("calls.some(x=>x.cmd==='plugin:window|set_ignore_cursor_events' && x.p.value)")
    before = sub.evaluate("calls.filter(x=>x.cmd==='plugin:window|cursor_position').length")
    sub.mouse.move(50, 20)
    sub.mouse.down(button='middle')
    sub.mouse.move(90, 40)
    sub.mouse.up(button='middle')
    assert sub.evaluate("calls.filter(x=>x.cmd==='plugin:window|cursor_position').length") == before
    assert sub.evaluate("savedPositions().length") == 1


if __name__=='__main__':
    dist=ROOT/'desktop/dist'
    assert (dist/'index.html').is_file(), 'Run npm run build in desktop first'
    with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Static,directory=str(dist))) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'))
            run(f'http://127.0.0.1:{server.server_port}/',browser,tmp)
            browser.close()
        server.shutdown()
