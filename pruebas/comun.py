"""Lo que comparten las dos pruebas: carpeta de la app, servidor local y navegador."""
import functools, glob, http.server, pathlib, sys, threading

if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
AQUI = pathlib.Path(__file__).resolve().parent
CARPETA = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else AQUI.parent  # por defecto, la app de este repositorio


class _Callado(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def servidor():
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(_Callado, directory=str(CARPETA)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{s.server_port}/'


def navegador(p):
    # el Chromium que trae el entorno en la nube, si está; si no, el de «python -m playwright install chromium»
    ya = glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')
    return p.chromium.launch(**({'executable_path': ya[0]} if ya else {}))
