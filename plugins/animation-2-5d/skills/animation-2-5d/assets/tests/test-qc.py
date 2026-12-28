#!/usr/bin/env python3
"""Uji pemeriksa mutu. Jalankan setiap habis mengubah mesin, pustaka tokoh, atau tools/qc*.py:  python3 assets/tests/test-qc.py
Film salah harus tertangkap semua, film benar harus bersih, dan pack.py harus menolak film yang belum diperiksa. Sekitar 3 menit."""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
D=Path(__file__).resolve().parent; S=D.parent.parent; T=Path(tempfile.mkdtemp(prefix='uji-qc-')); gagal=[]
def cek(n,b): print(('✓ ' if b else '✗ ')+n); b or gagal.append(n)
def jalan(p,*a): r=subprocess.run(a,cwd=p,capture_output=True,text=True); return r.returncode,r.stdout+r.stderr
for n in('faulty','fixed'):
    p=T/n; subprocess.run([sys.executable,str(S/'scripts/start.py'),str(p),'--judul','Uji QC'],check=True,stdout=subprocess.DEVNULL); shutil.copy(D/f'{n}-story.js',p/'web/story.js')
    k,t=jalan(p,sys.executable,'tools/qc.py','--cepat')
    if n=='fixed': cek('film benar lolos tanpa temuan',k==0); k==0 or print(t[-2500:]); k,t=jalan(p,sys.executable,'tools/pack.py'); cek('pack.py menolak film yang gambarnya belum dilihat',k!=0 and 'Belum boleh dibungkus' in t); continue
    for s,pola in {'X1':'miring','X2':'mulut','X3':'siku','X4':'diam','X5':'tertembus "gerobak"','X6':'kamera berada di dalam','X7':'tertembus "latar"|terpotong lantai'}.items(): cek(f'{s} tertangkap: {pola}',bool(re.search(rf'✗ {s}\b.*({pola})',t)))
    cek('film salah ditolak',k!=0)
shutil.rmtree(T,ignore_errors=True); print('\n✗ Gagal: '+', '.join(gagal) if gagal else '\n✓ Pemeriksa mutu bekerja'); sys.exit(1 if gagal else 0)
