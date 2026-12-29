#!/usr/bin/env python3
"""Bungkus film jadi ZIP yang dirender satu perintah di laptop. Jalankan dari folder proyek setelah mix.py dan subs.py:
  python3 tools/pack.py            -> output/<nama>-render.zip
  python3 tools/pack.py --uji      lalu ekstrak ke folder kosong dan render 40 frame untuk memastikan paketnya jalan
  python3 tools/pack.py --proyek   -> output/<nama>-project.zip: tanpa rekaman. Tambah --sertakan-vo untuk menyertakan suara, --daftar untuk meninjau isi"""
import json, os, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
def aset_proyek():
    aset = Path('assets-project.json')
    if not aset.is_file():
        sys.exit('Proyek lama tanpa assets-project.json. Buat daftar aset terlebih dahulu, agar file pribadi tidak ikut dikemas.')
    izin = set(json.loads(aset.read_text(encoding='utf-8')))
    for n in izin:
        p = Path(n)
        if (p.is_absolute() or p.drive or '..' in p.parts or not p.parts
            or p.parts[0] not in ('web','tools','library')
            or p.suffix.lower() not in ('.py','.js','.mjs','.json','.html','.jpg','.png','.ttf')):
            sys.exit(f'Aset tidak valid: {n}')
    return izin

def ekspor_proyek():
    nama = json.loads(Path('project.json').read_text(encoding='utf-8'))['nama']
    folder = Path('output')
    tujuan = folder / f'{nama}-project.zip'
    izin = aset_proyek()
    izin.update('assets-project.json project.json flow.json AGENTS.md GEMINI.md audio.py board.json cast.js main-character.js script.txt subs.txt thumb.json timing.json qc.json web/story.js web/world.js web/subs.json'.split())
    if '--sertakan-vo' in sys.argv:
        izin.update(('voice.mp3','voice.wav','voice.m4a'))
    files = []
    for n in sorted(izin):
        p = Path(n)
        if any(x.is_symlink() for x in (p,*p.parents)):
            sys.exit(f'Tautan simbolis tidak diizinkan: {p}')
        if p.is_file():
            files.append(p)
            print('  ',p.as_posix())
    if '--sertakan-vo' not in sys.argv:
        print('Rekaman dikecualikan. Simpan terpisah untuk melanjutkan proyek.')
    if '--daftar' in sys.argv: return
    folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as d:
        tmp = Path(d)/tujuan.name
        with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
            for p in files: z.write(p,f'{nama}-project/{p.as_posix()}')
        tmp.replace(tujuan)
    print(f'{tujuan}: {len(files)} berkas. Simpan ZIP ini secara privat.')

if '--proyek' in sys.argv:
    ekspor_proyek()
    sys.exit()
r=subprocess.run(['node','tools/build.mjs']); r.returncode and sys.exit(1)
# gerbang mutu: tanpa QC yang lolos dan review.md yang terisi, ZIP tidak dibuat. --paksa hanya kalau pemilik film sendiri yang memintanya
sys.path.insert(0,'tools'); from qc import kurang; from flow import belum
K=belum('cek')+kurang()
if K and '--paksa' not in sys.argv: sys.exit('✗ Belum boleh dibungkus:\n  '+'\n  '.join(K[:20]))
if K: print('! Dibungkus dengan --paksa walau QC belum lolos. Beri tahu pemilik film apa yang belum beres:\n  '+'\n  '.join(K[:20]))
F=json.load(open('film.json',encoding='utf-8')); nama=F['nama']; Z=Path(f'output/{nama}-render.zip'); Path('output').mkdir(exist_ok=True)
for p,k in(('final.wav','jalankan audio.py lalu tools/mix.py'),('web/subs.json','jalankan tools/subs.py')):
    if not Path(p).exists(): sys.exit(f'{p} belum ada: {k}')
BACA=f"""{F['judul'].upper()}: paket render

Hasilnya satu video, subtitle sudah menempel: output/{nama}.mp4

Yang dibutuhkan: Node 18+, ffmpeg, dan Google Chrome. Tidak perlu npm install.
   Mac       brew install node ffmpeg              (butuh Homebrew: https://brew.sh)
   Windows   winget install OpenJS.NodeJS.LTS
             winget install Gyan.FFmpeg            (lalu tutup dan buka lagi Terminal)

1. Ekstrak ZIP ini.
2. Buka Terminal di folder ini.
   Mac       ketik "cd " (pakai spasi), seret folder ini ke jendela Terminal, lalu Enter
   Windows   buka foldernya di Explorer, klik kolom alamat, ketik cmd, lalu Enter
3. Cek dulu versi kecilnya:

   node render.mjs --pratinjau

4. Kalau sudah cocok, render penuh:

   node render.mjs

Pilihan lain:
   node render.mjs --shot 6A,12C   render ulang shot itu saja
   node render.mjs --jendela 2     kurangi Chrome kalau laptop terasa berat (bawaan 3)

Kalau terputus, jalankan lagi perintah yang sama. Frame yang sudah jadi tidak diulang.
Folder "frame" dan "frame-preview" boleh dihapus setelah videonya jadi.
"""
R=f'{nama}-render/'
izin = aset_proyek() | {'web/toon.js','web/story.js','web/world.js','web/subs.json','web/package.json'}
with tempfile.TemporaryDirectory(dir=Z.parent) as tmp:
    audio = Path(tmp)/'audio.m4a'
    paket = Path(tmp)/Z.name
    subprocess.run(['ffmpeg','-v','error','-i','final.wav','-c:a','aac','-b:a','256k',str(audio)],check=True)
    with zipfile.ZipFile(paket,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(R+'README.txt',BACA)
        for p in (Path('tools/render.mjs'),Path('film.json'),audio):
            z.write(p,R+p.name)
        for n in sorted(izin):
            p=Path(n)
            if p.parts[0]!='web': continue
            if not p.is_file() or any(x.is_symlink() for x in (p,*p.parents)):
                sys.exit(f'Aset hilang atau berupa tautan: {p}')
            z.write(p,R+p.as_posix())
    if '--uji' in sys.argv:
        with zipfile.ZipFile(paket) as z: z.extractall(tmp)
        d=Path(tmp)/R
        jumlah=min(40,F['total'])
        subprocess.run(['node','render.mjs','--pratinjau','--rentang',f'0-{jumlah-1}'],cwd=d,check=True)
        m=len(list((d/'frame-preview').glob('*.jpg')))
        if m!=jumlah: sys.exit(f'Paket gagal: {m}/{jumlah} frame')
        print('✓ Paket berjalan dari folder kosong')
    paket.replace(Z)
with zipfile.ZipFile(Z) as hasil:
    print(f'{Z}: {Z.stat().st_size/1e6:.1f} MB, {len(hasil.namelist())} berkas')
