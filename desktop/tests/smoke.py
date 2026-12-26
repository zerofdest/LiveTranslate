"""Optional Chromium integration test. Run after npm run build, from project root.
Only native windows, device enumeration and model inference are simulated.
"""
import functools
import http.server
import os
from pathlib import Path
import sys
import tempfile
import threading
from copy import deepcopy
from unittest.mock import Mock

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from livetranslate.desktop import host, runtime, setup
from livetranslate.config import settings as store
from livetranslate.config.defaults import STARTUP_CONFIG
from livetranslate import i18n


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


def run(url, browser, tmp):
    errors = []
    store.SETTINGS_FILE = Path(tmp) / 'settings.json'
    i18n.set_lang("zh_TW")
    engine = host.Desktop()
    engine.setup = False
    app = runtime.Runtime(deepcopy(STARTUP_CONFIG), {
        'ui_lang': 'zh_TW', 'asr_language': 'ja', 'target_language': 'zh-hant',
        'subtitle_mode': {'enabled': True, 'auto_hide_timeout': 0, 'window_width': 900},
    }, False, None, None, Mock(), engine.emit)
    app.start = Mock()
    engine.runtime = app

    def open_view(name, width, height):
        def dispatch(method, params):
            try:
                if method == 'devices':
                    return {'result': {'inputs':[],'outputs':[]}, 'changes':[]}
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

    def shot(page, name):
        if target := os.environ.get("SMOKE_SHOTS"):
            page.screenshot(path=str(Path(target)/(name+'.png')))

    main = open_view('main',620,500)
    main.wait_for_function("calls.some(x=>x.p?.method==='ready')")
    main.wait_for_timeout(120)
    assert app.start.call_count == 1, errors
    main.evaluate("""() => {
       backend('status',{text:'CrispASR（Silero CPU / ASR GPU）'})
       backend('monitor',{rms:.08,mic:.025,vad:{threshold:.5,neg_threshold:.35,probability:.75,status:'SPEECH'}})
       backend('resources',{cpu:6,rss:337})
       backend('stats',{asr:2,translated:2,prompt:85,completion:26})
       backend('message',{id:1,language:'ja',time:'10:27:05',text:'音声、ちゃんと聞こえてる？',asrMs:115})
       backend('translation',{id:1,text:'聲音聽得清楚嗎？',ms:90})
       backend('message',{id:2,language:'ja',time:'10:27:08',text:'今日はみんなで新しいマップを見に行こう。',asrMs:109})
       backend('translation',{id:2,text:'今天大家一起去看看新地圖吧。',ms:132})
       backend('log',{time:'10:27:08',level:'INFO',text:'ready'})
    }""")
    main.wait_for_selector('article .tl')
    shot(main,'main')
    assert main.locator('article').count()==2
    main.locator('select').nth(1).select_option('en')
    main.wait_for_function("document.querySelectorAll('select')[1].value==='en'")
    assert app.settings()['target_language']=='en'
    main.evaluate("signal('native','both')")
    assert '聲音' in main.evaluate("calls.find(x=>x.cmd==='export_text').p.text")
    main.evaluate("signal('native','logs')")
    main.wait_for_selector('.logs .INFO')
    main.evaluate("signal('native','logs')")
    main.wait_for_selector('.meters')
    assert '40%' in main.locator('.meters').inner_text()
    assert '337 MB' in main.locator('.stats').inner_text()
    main.evaluate("signal('native','through')")
    main.wait_for_function("calls.some(x=>x.cmd==='overlay_through' && x.p.enabled && x.p.header>40)")
    main.evaluate("signal('native','show')")
    main.wait_for_function("calls.some(x=>x.cmd==='overlay_through' && !x.p.enabled)")
    main.set_viewport_size({'width':390, 'height':260})
    main.wait_for_timeout(80)
    shot(main,'small')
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
    sub.evaluate("backend('subtitle',{text:'テスト',translations:{'':'A live subtitle'}})")
    sub.get_by_text('A live subtitle').wait_for()
    shot(sub,'sub')
    test_subtitle_drag(sub, main, app)
    main.close()
    app.handle('patch', {'changes': {'subtitle_mode': {'auto_hide_timeout': 1}}})
    sub.evaluate("s=>backend('settings',s)", app.settings())
    sub.wait_for_function("getComputedStyle(document.querySelector('main')).visibility==='hidden'")
    sub.evaluate("backend('clear',{})")
    sub.close()
    settings=open_view('settings',1040,740)
    settings.wait_for_selector('.editor')
    settings.wait_for_timeout(300)
    shot(settings,'settings')
    settings.evaluate("signal('editor-intent',{language:'ja'})")
    settings.wait_for_function("document.querySelectorAll('.editor select')[2].value==='ja'")
    assert app.settings()['ui_lang']=='zh_TW'
    settings.locator('nav button').nth(1).click()
    settings.wait_for_timeout(160)
    shot(settings,'translation')
    settings.evaluate("signal('native','close-settings')")
    settings.wait_for_selector('.editor',state='detached')
    settings.evaluate("signal('native','open-settings')")
    settings.wait_for_selector('.editor')
    settings.close()
    engine.setup=True
    engine.runtime=setup.Setup()
    first=open_view('main',1040,740)
    first.wait_for_selector('.routes')
    shot(first,'first')
    first.locator('.routes button').last.click()
    first.wait_for_selector('.editor')
    first.locator('.editor-footer .buttons button').first.click()
    first.wait_for_selector('.routes')
    first.close()
    app.close()
    assert not errors,errors
    print('PASS · bootstrap, overlay, 203 rows, hot edit, logs, export, subtitle drag, settings, setup')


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
