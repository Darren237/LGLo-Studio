"""Loopback-only LGLo Studio. All compilation happens in disposable workspaces."""
import argparse, base64, json, mimetypes, os, secrets, subprocess, sys, tempfile
import threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from build import ROOT, BUILD, EXE, tool
from compile import frontend, CompileError
import live
from lower import Lower
from emit_c import generate

DIST = ROOT / "studio/dist"
TOKEN = secrets.token_hex(32)
LOCK = threading.BoundedSemaphore(2)
LIMIT = 128 * 1024

def bounded_run(path, data):
    """Drain output concurrently, stop long or excessively verbose programs."""
    proc = subprocess.Popen([str(path)], cwd=path.parent, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = bytearray()
    def read():
        while True:
            chunk = proc.stdout.read1(4096)
            if not chunk:
                break
            out.extend(chunk)
            if len(out)>LIMIT:
                proc.kill()
                break
    def send():
        try:
            with proc.stdin:
                proc.stdin.write(data.encode())
        except OSError:
            pass
    workers = [threading.Thread(target=fn,daemon=True) for fn in (read, send)]
    for th in workers:
        th.start()
    reason=''
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        reason='Programme interrompu après 5 secondes.'
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        for th in workers:
            th.join()
        proc.stdout.close()
    if len(out)>LIMIT:
        reason='Programme interrompu après 128 Kio de sortie.'
    return dict(output=out[:LIMIT].decode('utf8','replace').replace('\r\n','\n'),
                exit=proc.returncode, error=reason)

def process(data, stream=None):
    mode=data.get('action')
    source=data.get('source')
    stdin=data.get('input','')
    if mode not in ('analyse','compile','run') or not isinstance(source,str) or not isinstance(stdin,str):
        raise ValueError('Requête invalide.')
    if len(source.encode())>LIMIT or len(stdin.encode())>32768:
        raise ValueError('Limite de 128 Kio de code ou 32 Kio d’entrée dépassée.')
    res={'error':''}
    try:
        p=subprocess.run([BUILD/EXE,'--ast','-'],input=source.encode(),capture_output=True,timeout=8)
        if p.returncode:
            res['error']=p.stderr[:LIMIT].decode('utf8','replace') or 'Analyse interrompue.'
            return res
        tree=json.loads(p.stdout)
        res['tree']=tree
        ir=Lower().program(tree)
        res['ir']=ir
        code=generate(ir)
        res['c']=code
        if mode=='analyse':
            return res
        with tempfile.TemporaryDirectory(dir=BUILD) as d:
            from pathlib import Path
            cwd=Path(d)
            src=cwd/'programme.c'
            exe=cwd/('programme.exe' if os.name=='nt' else 'programme')
            src.write_text(code,encoding='utf8')
            gcc=subprocess.run([tool('CC','gcc'),'-std=c11','-Wall','-Wextra','-Werror','-O2',
                                str(src),'-o',str(exe)],capture_output=True,timeout=40)
            if gcc.returncode:
                res['error']=gcc.stderr.decode('utf8','replace')[:1600].replace(str(cwd),'build')
                return res
            res['exe']=base64.b64encode(exe.read_bytes()).decode('ascii')
            res['suffix']=exe.suffix
            if mode=='run':
                if stream and data.get("interactive") is True and not stdin.strip():
                    stream(res)
                    return live.execute(exe, stream)
                res.update(bounded_run(exe,stdin))
    except (BrokenPipeError, ConnectionResetError):
        raise
    except CompileError as e:
        res['error']=str(e)
    except (OSError,subprocess.TimeoutExpired,RecursionError,ValueError,SystemExit) as exc:
        return {'error':'Compilation interrompue. Vérifiez les outils, la durée ou la profondeur des expressions. '+str(exc)[:160]}
    return res

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, payload, mime='application/json', status=200):
        if not isinstance(payload, bytes):
            payload=json.dumps(payload,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(payload)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self' data:; img-src 'self' blob: data:; worker-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.headers.get('Host')!=self.server.host:
            return self.send_error(403)
        path=urlsplit(self.path).path
        if path=='/api/examples':
            if self.headers.get('X-Studio')!=TOKEN:
                return self.send_error(403)
            return self.reply({p.name:p.read_text('utf8') for p in sorted((ROOT/'examples').glob('*.lglo'))})
        if path in ('/','/index.html'):
            return self.reply((DIST/'index.html').read_bytes().replace(b'STUDIO_TOKEN',TOKEN.encode()),'text/html; charset=utf-8')
        item=(DIST/path.lstrip('/')).resolve()
        if not item.is_relative_to(DIST.resolve()) or not item.is_file():
            return self.send_error(404)
        mime={'.js':'text/javascript','.css':'text/css','.woff2':'font/woff2'}.get(item.suffix)
        self.reply(item.read_bytes(),mime or mimetypes.guess_type(item)[0] or 'application/octet-stream')

    def do_POST(self):
        self.connection.settimeout(12)
        if (self.path not in ('/api/build','/api/control') or self.headers.get('Host')!=self.server.host
            or self.headers.get('Origin')!='http://'+self.server.host
            or self.headers.get('X-Studio')!=TOKEN or self.headers.get_content_type()!='application/json'):
            return self.send_error(403)
        job = self.path == '/api/build'
        if job and not LOCK.acquire(False):
            return self.reply({'error':'Studio est occupé. Réessayez dans un instant.'},status=429)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=1024*1024:
                raise ValueError('Requête trop volumineuse.')
            data=json.loads(self.rfile.read(size))
            if not isinstance(data,dict):
                raise ValueError('Requête invalide.')
            if not job:
                return self.reply(live.control(data))
            start=time.monotonic()
            self.streaming=False
            def stream(packet):
                if not self.streaming:
                    self.send_response(200)
                    self.send_header('Content-Type','application/x-ndjson')
                    self.send_header('Cache-Control','no-store')
                    self.send_header('X-Content-Type-Options','nosniff')
                    self.end_headers()
                    self.streaming=True
                self.wfile.write(json.dumps(packet).encode()+b'\n')
                self.wfile.flush()
            result=process(data,stream)
            result['ms']=round(1000*(time.monotonic()-start))
            stream(result) if self.streaming else self.reply(result)
        except (ValueError,RecursionError) as e:
            self.reply({'error':str(e)[:240]},status=400)
        except (BrokenPipeError,ConnectionResetError):
            pass
        finally:
            if job:
                LOCK.release()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--no-browser',action='store_true')
    parser.add_argument('--port',type=int,default=47321)
    args=parser.parse_args()
    if not (DIST/'index.html').exists():
        sys.exit('Interface absente. Dans studio, lancer npm ci puis npm run build.')
    if (ROOT/"src/lglo.y").is_file() or not (BUILD/EXE).is_file():
        frontend()
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
        server.host='127.0.0.1:'+str(server.server_port)
        url='http://'+server.host
        print('LGLo Studio',url,'\nCtrl+C pour fermer le serveur.',flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
