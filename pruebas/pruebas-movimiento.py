"""Comprueba abrir, cerrar, deslizar y «atrás». Usa una edición fija (edicion-prueba.json) para que no dependa de las noticias del día."""
import datetime, json
from playwright.sync_api import sync_playwright
from comun import AQUI, CARPETA, servidor, navegador

U = servidor()
ED = json.loads((AQUI / 'edicion-prueba.json').read_text(encoding='utf-8')); ED['fecha'] = datetime.date.today().isoformat(); ED = json.dumps(ED, ensure_ascii=False)
H = (CARPETA / 'index.html').read_text(encoding='utf-8'); i = H.index('try { if (history.state?.n)')
H = H[:i] + 'window.openStory=openStory;window.closeStory=closeStory;window.$=$;window.det=det;Object.defineProperties(window,{openId:{get:()=>openId},tab:{get:()=>tab},pila:{get:()=>pila},paso:{get:()=>paso}});\n' + H[i:]
mal = []
def ok(n, c, x=''):
    print('ok   ' if c else 'FALLA', n, x)
    if not c: mal.append(n)
REC = "()=>{window._f=[];window._r=true;const t0=performance.now();const k=()=>{const d=document.querySelector('#detail'),v=document.querySelector('.view.on'),s=[...document.querySelectorAll('.sombra')].pop();_f.push([Math.round(performance.now()-t0),+(d.getBoundingClientRect().left-document.querySelector('#app').getBoundingClientRect().left).toFixed(1),+(s||v).getBoundingClientRect().left.toFixed(1),getComputedStyle(d).visibility]);if(_r)requestAnimationFrame(k)};k()}"
def salto(f, w):
    x = [a[1] for a in f if a[3] == 'visible']; return max([abs(b - a) for a, b in zip(x, x[1:])] or [0]) / w
IPH = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1'
with sync_playwright() as p:
    b = navegador(p)
    for nom, ua, red in (('iPhone', IPH, None), ('Android', None, None), ('Reducir mov.', IPH, 'reduce')):
        print('==', nom); c = b.new_context(viewport={'width': 414, 'height': 896}, is_mobile=True, has_touch=True, service_workers='block', reduced_motion=red, **({'user_agent': ua} if ua else {})); g = c.new_page(); er = []; g.on('pageerror', lambda e: er.append(str(e)))
        g.route(lambda u: u.split('#')[0].split('?')[0] == U, lambda r: r.fulfill(content_type='text/html; charset=utf-8', body=H))
        g.route(lambda u: u.split('?')[0] == U + 'edition.json', lambda r: r.fulfill(content_type='application/json; charset=utf-8', body=ED))
        g.goto('about:blank'); g.goto(U); g.evaluate("localStorage.setItem('brief-instalar','9999999999999');localStorage.setItem('brief-valores',JSON.stringify({ids:['BBVA','NVDA'],tesis:{}}))"); g.reload(); g.wait_for_timeout(2600)
        cd = c.new_cdp_session(g)
        def t(tipo, x=0, y=0): cd.send('Input.dispatchTouchEvent', {'type': tipo, 'touchPoints': [] if tipo in ('touchEnd', 'touchCancel') else [{'x': x, 'y': y}]})
        def desl(x0, x1, ms=160, n=12, y=450, fin=True, dy=0):
            t('touchStart', x0, y)
            for i in range(1, n + 1): g.wait_for_timeout(ms / n); t('touchMove', x0 + (x1 - x0) * i / n, y + dy * i / n)
            if fin: t('touchEnd')
        est = lambda: g.evaluate("()=>({open:openId,vis:getComputedStyle(det).visibility,left:det.getBoundingClientRect().left,vl:document.querySelector('.view.on').getBoundingClientRect().left,tab,pila:pila.length,paso,len:history.length,somb:document.querySelectorAll('.sombra').length,hash:location.hash,url:location.pathname})")
        rec = lambda: g.evaluate(REC)
        def fin(): g.evaluate("_r=false"); return g.evaluate("_f")
        cer = lambda e: e['open'] is None and e['vis'] == 'hidden' and e['vl'] == 0 and e['somb'] == 0 and e['paso'] == 0
        g.click('#tabs [data-tab=noticias]'); g.wait_for_timeout(300)
        rec(); g.tap('#list .item >> nth=1'); g.wait_for_timeout(900); f = fin(); e = est()
        ok('abre', e['open'] and e['left'] == 0 and e['paso'] == 1, f"salto mayor {salto(f, 414):.0%} · fotogramas {len([a for a in f if 0 < a[1] < 414])}")
        rec(); g.tap('#back'); g.wait_for_timeout(800); f = fin(); ok('cierra con el botón', cer(est()), f"salto mayor {salto(f, 414):.0%}")
        g.tap('#list .item >> nth=2'); g.wait_for_timeout(700); rec(); desl(5, 260); g.wait_for_timeout(700); f = fin(); e = est(); ok('desliza y cierra', cer(e), f"salto mayor {salto(f, 414):.0%} · acompaña {min(a[2] for a in f):.0f}px")
        g.tap('#list .item >> nth=2'); g.wait_for_timeout(700); desl(38, 90, 400); g.wait_for_timeout(600); e = est(); ok('desliza poco y se queda', e['open'] and e['left'] == 0)
        desl(8, 200, 200, fin=False); t('touchCancel'); g.wait_for_timeout(600); e = est(); ok('gesto cancelado vuelve a su sitio', e['open'] and e['left'] == 0)
        y = g.evaluate("$('#art').scrollTop"); desl(12, 16, 200, dy=-200); g.wait_for_timeout(300); ok('desde el borde también se puede bajar', g.evaluate("$('#art').scrollTop") > y + 100)
        rec(); g.evaluate('history.back()'); g.wait_for_timeout(800); f = fin(); ok('«atrás» del sistema', cer(est()) and est()['url'] == '/', f"salto mayor {salto(f, 414):.0%}")
        # ficha → noticia → volver
        g.click('#tabs [data-tab=finanzas]'); g.click('[data-modo=mis]'); g.wait_for_timeout(300); g.tap('[data-open="v:BBVA"]'); g.wait_for_timeout(700); g.fill('#tesis', 'mi tesis'); g.evaluate("$('#art').scrollTop=150"); g.wait_for_timeout(100)
        rec(); g.evaluate("document.querySelector('#art [data-open]').click()"); g.wait_for_timeout(800); f = fin(); e = est(); ok('de ficha a noticia deslizando', e['pila'] == 1 and e['open'] == 'ia-bbva' and e['left'] == 0, f"salto mayor {salto(f, 414):.0%} · botón «{g.inner_text('#backt')}»")
        desl(5, 280); g.wait_for_timeout(700); e = est(); ok('vuelve a la ficha donde estaba', e['open'] == 'v:BBVA' and e['somb'] == 0 and e['left'] == 0 and abs(g.evaluate("$('#art').scrollTop") - 150) < 3 and g.input_value('#tesis') == 'mi tesis', str(e))
        g.evaluate("document.querySelector('#art [data-open]').click()"); g.wait_for_timeout(600); g.evaluate("closeStory();closeStory()"); g.wait_for_timeout(1500); ok('doble atrás seguido', cer(est()), str(est()))
        g.tap('[data-open="v:BBVA"]'); g.wait_for_timeout(120); g.evaluate('closeStory()'); g.wait_for_timeout(1500); ok('abrir y cerrar a mitad', cer(est()))
        for i in range(4): g.evaluate("openStory('kiev')"); g.wait_for_timeout(60); g.evaluate("closeStory()"); g.wait_for_timeout(40)
        g.wait_for_timeout(1800); ok('toques muy rápidos', cer(est()), str(est()))
        g.evaluate("openStory('kiev')"); g.wait_for_timeout(600); g.click('#tabs [data-tab=ia]'); g.wait_for_timeout(1000); e = est(); ok('cambiar de sección con noticia abierta', cer(e) and e['tab'] == 'ia' and e['hash'] == '#ia', str(e))
        g.evaluate("openStory('ia-bbva')"); g.wait_for_timeout(600); g.click('#tabs [data-tab=ia]'); g.wait_for_timeout(1000); ok('misma sección cierra', cer(est()))
        for to, s in (('leccion', 'finanzas'), ('iaconcepto', 'ia')):
            g.click('#tabs [data-tab=hoy]'); g.wait_for_timeout(300); g.evaluate("([s,i])=>{window._y=[];document.querySelector(`[data-to=${i}]`).click();const e=document.getElementById(i);let n=0;const k=()=>{_y.push(Math.round(e.getBoundingClientRect().top));if(n++<50)requestAnimationFrame(k)};k()}", [s, to]); g.wait_for_timeout(1100); y = g.evaluate('_y'); ok('Hoy aprendes → ' + to, max(y) - min(y) <= 1 and 0 <= y[-1] < 500, f'posición {y[0]}→{y[-1]}')
        # historia → su noticia → la misma historia: vuelve atrás en vez de apilar
        if g.query_selector('#historia'):
            g.click('#tabs [data-tab=hoy]'); g.wait_for_timeout(300); g.evaluate("document.querySelector('#historia button').click()"); g.wait_for_timeout(700); h = est()['open']; g.evaluate("document.querySelector('.pq [data-open]').click()"); g.wait_for_timeout(700); e = est(); ok('de historia a noticia', e['pila'] == 1 and g.inner_text('#backt') == 'Historia')
            g.evaluate("i=>document.querySelector(`#detail:not(.sombra) #art [data-open='${i}']`).click()", h); g.wait_for_timeout(800); e = est(); ok('de la noticia a su historia, sin apilar', e['open'] == h and e['pila'] == 0 and e['paso'] == 1 and e['left'] == 0, str(e))
            desl(5, 280); g.wait_for_timeout(900); ok('y se cierra con el gesto', cer(est()) and est()['tab'] == 'hoy')
        else: ok('la edición de prueba trae Historia', False)
        ok('sin errores', not er, str(er)); g.close()
    b.close()
print('TODO BIEN' if not mal else mal); raise SystemExit(bool(mal))
