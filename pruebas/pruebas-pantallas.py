"""Recorre la app en 4 pantallas con la edición de hoy y avisa de textos pequeños, poco contraste, cortes y errores."""
import json, tempfile, pathlib, io
from playwright.sync_api import sync_playwright
from PIL import Image
from comun import CARPETA, servidor, navegador

U = servidor(); SAL = pathlib.Path(tempfile.gettempdir())
ED = json.loads((CARPETA / 'edition.json').read_text(encoding='utf-8'))
conPrecio = [v['id'] for v in ED.get('valores', {}).get('lista', [])]
FICHAS = ['v:' + i for i in conPrecio[:2]] + ['v:TEF']  # dos con gráfico y una que normalmente no lo tiene
NOTICIAS = [x['id'] for x in ED['noticias'][:2]] + [x['id'] for x in ED['ia']['noticias'][:1]]
DETALLES = [x['id'] for x in ED.get('historia', [])] + NOTICIAS + FICHAS
CAPTURA = {NOTICIAS[0], FICHAS[0]}
SIGO = json.dumps({'ids': conPrecio[:3] + ['TEF', 'x:OpenAI'], 'tesis': {}})

CK = r'''()=>{const o=[];const L=c=>{const v=c.match(/[\d.]+/g).map(Number);const f=x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4};return [.2126*f(v[0])+.7152*f(v[1])+.0722*f(v[2]),v[3]??1]};
for(const el of document.querySelectorAll('body *')){const r=el.getBoundingClientRect();if(!r.width||!r.height||el.closest('[inert],[hidden],[aria-hidden=true]'))continue;const s=getComputedStyle(el);if(s.visibility=='hidden')continue;
const own=[...el.childNodes].some(n=>n.nodeType==3&&n.textContent.trim());
if(own&&!el.closest('svg')){if(parseFloat(s.fontSize)<11.5)o.push('letra '+s.fontSize+' '+el.textContent.trim().slice(0,25));let p=el,b;while(p){b=L(getComputedStyle(p).backgroundColor.replace('transparent','rgba(0,0,0,0)'));if(b[1]>.7)break;p=p.parentElement}const a=L(s.color)[0],c=p?b[0]:1;const k=(Math.max(a,c)+.05)/(Math.min(a,c)+.05);if(k<4.4)o.push('contraste '+k.toFixed(1)+' '+el.textContent.trim().slice(0,25));if(el.scrollWidth>el.clientWidth+2&&s.overflow!='visible'&&s.overflowX=='hidden')o.push('cortado '+el.textContent.trim().slice(0,30))}
if(el.matches('button,a[href],input')&&r.height<30&&r.right>0&&r.left<innerWidth&&!el.closest('p'))o.push('toque '+Math.round(r.height)+' '+(el.textContent||el.type).trim().slice(0,25))
if(el.matches('button,a')&&!(el.textContent.trim()||el.getAttribute('aria-label')))o.push('sin nombre '+el.outerHTML.slice(0,60))}
return [...new Set(o)]}'''

with sync_playwright() as p:
    b = navegador(p); fs = []; er = []; pr = {}; raras = set(); noabre = set()
    foto = lambda g: Image.open(io.BytesIO(g.screenshot())).convert('RGB')
    for nom, w, h, esq in (('SE', 320, 568, 'light'), ('iPhone11', 414, 896, 'light'), ('iPhone11osc', 414, 896, 'dark'), ('PC', 1366, 768, 'light')):
        c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 700, has_touch=w < 700, color_scheme=esq, service_workers='block'); g = c.new_page()
        g.on('pageerror', lambda e, nom=nom: er.append(nom + ' ' + str(e)))
        listo = []  # la primera carga se interrumpe a propósito: solo cuentan los fallos posteriores
        g.on('requestfailed', lambda r: raras.add('FALLA ' + r.url.split('?')[0]) if listo else None)
        g.on('request', lambda r: raras.add('EXTERNA ' + r.url) if not r.url.startswith((U, 'data:', 'blob:')) else None)
        g.goto(U); g.evaluate("s=>{localStorage.setItem('brief-instalar','9999999999999');localStorage.setItem('brief-valores',s)}", SIGO); g.reload(); listo.append(1); g.wait_for_timeout(2800)
        for t in ('hoy', 'noticias', 'finanzas', 'mis', 'ia'):
            g.click('[data-modo=mis]' if t == 'mis' else f'#tabs [data-tab={t}]'); g.wait_for_timeout(700)
            if g.evaluate('document.documentElement.scrollWidth') > w: pr.setdefault('se sale de ancho', set()).add(nom + '/' + t)
            for x in g.evaluate(CK): pr.setdefault(x, set()).add(nom + '/' + t)
            if nom in ('SE', 'PC'): fs.append((nom, foto(g)))
        for i in DETALLES:
            g.evaluate("i=>{const q=document.createElement('button');q.dataset.open=i;document.body.append(q);q.click();q.remove()}", i); g.wait_for_timeout(700)
            if g.evaluate("getComputedStyle(document.querySelector('#detail')).visibility") != 'visible': noabre.add(i); continue
            for x in g.evaluate(CK): pr.setdefault(x, set()).add(nom + '/' + i)
            if g.evaluate("document.querySelector('#art').scrollWidth>document.querySelector('#art').clientWidth+1"): pr.setdefault('detalle ancho', set()).add(nom + '/' + i)
            if nom == 'SE' and i in CAPTURA: fs.append((nom, foto(g)))
            g.keyboard.press('Escape'); g.wait_for_timeout(500)
        c.close()
    b.close()
print('Edición', ED['fecha'], '· abiertas:', len(DETALLES), 'pantallas de detalle')
print('Peticiones raras:', raras or 'ninguna'); print('Errores:', er or 'ninguno'); print('No se abren:', noabre or 'ninguna')
for k, v in sorted(pr.items()): print('AVISO', k, '→', sorted(v)[:4], len(v))
s = [f for n, f in fs if n == 'SE']; w = Image.new('RGB', (320 * len(s), 568)); [w.paste(f, (320 * i, 0)) for i, f in enumerate(s)]; w.save(SAL / 'brief-movil.png')
s = [f for n, f in fs if n == 'PC']; w = Image.new('RGB', (683 * 3, 768)); [w.paste(f.resize((683, 384)), (683 * (i % 3), 384 * (i // 3))) for i, f in enumerate(s)]; w.save(SAL / 'brief-pc.png')
print('Capturas:', SAL / 'brief-movil.png', SAL / 'brief-pc.png')
mal = bool(raras or er or noabre or pr); print('HAY COSAS QUE MIRAR' if mal else 'TODO BIEN'); raise SystemExit(mal)
