#!/usr/bin/env python3
"""Cek alat sebelum mulai dan pasang yang bisa dipasang sendiri:  python3 scripts/setup.py
Baris terakhir menyebut tempat kerja: awan (hasil akhir = ZIP render) atau komputer pengguna (render langsung)."""
import importlib, importlib.util, os, platform, shutil, subprocess, sys, tempfile, http.server, time
from pathlib import Path
S=Path(__file__).resolve().parent; OS=platform.system()
def jalan(*a,t=60):
    try: p=subprocess.run(a,capture_output=True,text=True,timeout=t); return p.returncode,(p.stdout or '').strip()
    except (OSError,subprocess.TimeoutExpired): return 1,''
PASANG={'node':{'Darwin':'brew install node','Windows':'winget install OpenJS.NodeJS.LTS','Linux':'pasang Node.js 18 ke atas dari nodejs.org'},
        'ffmpeg':{'Darwin':'brew install ffmpeg','Windows':'winget install Gyan.FFmpeg','Linux':'sudo apt install ffmpeg'},
        'chrome':{'Darwin':'pasang Google Chrome dari google.com/chrome','Windows':'pasang Google Chrome dari google.com/chrome','Linux':'npx playwright install chromium'}}
kurang=[]
# Python
MODUL={'numpy':'numpy','cv2':'opencv-python-headless','PIL':'pillow'}; belum=lambda:[p for m,p in MODUL.items() if importlib.util.find_spec(m) is None]
if belum():
    pip=[sys.executable,'-m','pip','install','-q',*belum()]
    if jalan(*pip,t=600)[0]: jalan(*pip,'--break-system-packages',t=600)
    importlib.invalidate_caches()
if belum(): kurang.append('modul Python: pip install '+' '.join(belum()))
# Node
r,v=jalan('node','--version'); node=r==0 and int(v.lstrip('v').split('.')[0] or 0)>=18
if not node: kurang.append(f"Node.js 18+{' (sekarang '+v+')' if v else ''}: {PASANG['node'].get(OS,PASANG['node']['Linux'])}")
if any(jalan(cmd,'-version')[0] for cmd in ('ffmpeg','ffprobe')): kurang.append('ffmpeg dan ffprobe: '+PASANG['ffmpeg'].get(OS,PASANG['ffmpeg']['Linux']))
def webgl(chrome):
    # Baca satu piksel dari frame WebGL2. Tidak mengakses profil pengguna.
    html = b'''<!doctype html><canvas width="1" height="1"></canvas><script>
    const gl = document.querySelector('canvas').getContext('webgl2');
    if (gl) {
      gl.clearColor(0,1,0,1);
      gl.clear(gl.COLOR_BUFFER_BIT);
      const pixel = new Uint8Array(4);
      gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
      if (pixel[1] === 255 && pixel[3] === 255) fetch('/ok');
    }
    </script>'''
    class Probe(http.server.BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def do_GET(self):
            if self.path=='/ok': self.server.ok=True
            self.send_response(200)
            self.send_header('Content-Type','text/html')
            self.send_header('Connection','close')
            self.end_headers()
            if self.path=='/': self.wfile.write(html)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp, http.server.HTTPServer(('127.0.0.1',0),Probe) as srv:
        srv.timeout=.4
        srv.ok=False
        args=[chrome,'--headless=new','--no-first-run','--disable-background-networking','--user-data-dir='+tmp]
        if OS=='Linux': args+=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']
        if OS=='Darwin': args+=['--use-angle=metal']
        args.append('http://127.0.0.1:%d/' % srv.server_port)
        with subprocess.Popen(args,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as proc:
            try:
                akhir=time.monotonic()+50
                while not srv.ok and proc.poll() is None and time.monotonic()<akhir:
                    srv.handle_request()
                return srv.ok
            finally:
                proc.terminate()
                try: proc.wait(timeout=5)
                except subprocess.TimeoutExpired: proc.kill()

# Chrome: pencariannya sama dengan yang dipakai render.mjs
if node:
    cari=lambda: jalan('node',str(S/'render.mjs'),'--chrome')
    r,c=cari()
    if r and OS=='Linux': jalan('npx','--yes','playwright','install','chromium',t=600); r,c=cari()
    if r: kurang.append('Google Chrome: '+PASANG['chrome'].get(OS,PASANG['chrome']['Linux']))
    else:
        try:
            if not webgl(c): kurang.append('Chrome tidak bisa menggambar satu frame WebGL2. Periksa CHROME dan driver grafis.')
        except OSError as e: kurang.append(f'Chrome tidak dapat dijalankan: {e}')
komputer=OS in('Darwin','Windows') or any(Path('/dev/dri').glob('renderD*')) or shutil.which('nvidia-smi') is not None
for k in kurang: print('✗ '+k)
if not kurang: print('✓ semua alat siap')
print('Tempat kerja: '+('komputer pengguna, render langsung di sini' if komputer else 'awan tanpa GPU, hasil akhir dikirim sebagai ZIP render')); sys.exit(1 if kurang else 0)
