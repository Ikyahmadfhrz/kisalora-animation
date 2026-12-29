"""Regresi V1.0. Jalankan dari folder skill dengan Python 3.10+, Node, Chromium dan FFmpeg."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave
import zipfile

SKILL = Path(__file__).resolve().parents[2]
REPO = SKILL.parents[3]
PY = sys.executable


def run(*args, gagal=False):
    r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', timeout=300)
    assert bool(r.returncode) == gagal, (args, r.stdout, r.stderr)
    return r.stdout + r.stderr


def periksa():
    # Folder kerja dan HOME sengaja kosong, tanpa data pengguna.
    p = Path('film')
    p.mkdir()
    asli = p/'script.txt'
    asli.write_text('jangan ditimpa')
    assert 'tidak kosong' in run(PY, SKILL/'scripts/start.py', p, gagal=True)
    assert asli.read_text() == 'jangan ditimpa'
    print('01 Naskah tetap utuh')
    run(PY, REPO/'install.py')
    marker = Path.home()/'.agents/skills/animation-2-5d/lokal.txt'
    marker.write_text('uji')
    run(PY, REPO/'install.py')
    backups = list((Path.home()/'.agents/backups').glob('*/animation-2-5d/lokal.txt'))
    assert len(backups) == 1 and backups[0].read_text() == 'uji'
    print('03 Cadangan instalasi tersedia')
    run(PY, SKILL/'scripts/start.py','uji','--tokoh',SKILL/'assets/template/main-character.js')
    os.chdir('uji')
    Path('catatan.txt').write_text('simulasi')
    Path('web/catatan.json').write_text('{}')
    Path('voice.mp3').write_bytes(b'dummy')
    archive = Path('output/uji-project.zip')
    assert 'voice.mp3' not in run(PY,'tools/pack.py','--proyek','--daftar')
    assert not archive.exists()
    for voice in (False, True):
        args = ['--sertakan-vo'] if voice else []
        run(PY,'tools/pack.py','--proyek',*args)
        with zipfile.ZipFile(archive) as z:
            assert not z.testzip()
            assert 'uji-project/tools/flow.py' in z.namelist()
            assert ('uji-project/voice.mp3' in z.namelist()) == voice
            assert not any('catatan' in n for n in z.namelist())
    print('02 Ekspor selektif dan pilihan rekaman')
    Path('voice.mp3').unlink()
    sys.path.insert(0,str(Path('tools').resolve()))
    import flow
    Path('audio.py').write_text('# uji')
    Path('film.json').write_text('{"total":30}')
    Path('timing.json').write_text('{"kata":[{"e":1}]}')
    for name,sr in [('lama.wav',32000),('final.wav',48000)]:
        with wave.open(name,'wb') as w:
            w.setparams((1,2,sr,0,'NONE','NONE'))
            w.writeframes(bytes(sr*2))
    sub = Path('subs.txt')
    sub.write_text('0.00-1.00 | *UJI* | y=0.75')
    run(PY,'tools/subs.py')
    assert not flow.cek_suara(flow.baca())
    for times,y in [('0.25-1.00',0.75),('0.00-1.00',0.5),('0.00-0.95',0.75)]:
        sub.write_text(f'{times} | *UJI* | y={y}')
        assert 'Subtitle belum dipasang' in str(flow.cek_suara(flow.baca()))
    run(PY,'tools/subs.py')
    assert not flow.cek_suara(flow.baca())
    print('05 Waktu dan posisi subtitle divalidasi')
    Path('output/uji-render.zip').write_bytes(b'rusak')
    assert flow.cek_kirim(flow.baca())
    print('06 ZIP rusak ditolak')
    browser = run('node','tools/render.mjs','--chrome').strip()
    assert Path(browser).is_file()
    print('07 Lokasi browser tersedia. Uji WebGL dijalankan lewat setup.py.')
    shutil.copy(SKILL/'assets/tests/fixed-story.js','web/story.js')
    run('node','tools/build.mjs')
    # Satu frame asli cukup untuk menguji penanda cache dan audio dengan cepat.
    film = json.loads(Path('film.json').read_text())
    film.update(total=30, shot=[dict(id='X1',a=0,b=14),dict(id='X2',a=15,b=29)])
    Path('film.json').write_text(json.dumps(film))
    render = ('node','tools/render.mjs','--pratinjau','--jendela','1')
    cache = Path('frame-preview')
    cache.mkdir()
    cap = cache/'version.txt'
    cap.write_text('versi-lama')
    old = cache/'0015.jpg'
    old.write_bytes(b'lama')
    run(*render,'--shot','X1,SALAH',gagal=True)
    assert cap.read_text()=='versi-lama' and old.read_bytes()==b'lama'
    run(*render,'--shot','X1','--rentang','0-0')
    assert not old.exists() and cap.read_text()!='versi-lama'
    first = cache/'0000.jpg'
    assert first.stat().st_size>100
    print('08 Shot salah tidak merusak cache. Versi baru membuang frame usang.')
    for i in range(1,30):
        shutil.copy(first,cache/f'{i:04d}.jpg')
    run('ffmpeg','-v','error','-i','lama.wav','-c:a','aac','audio.m4a')
    run(*render)
    mp4='output/uji-preview.mp4'
    assert run('ffprobe','-v','error','-select_streams','a','-show_entries',
               'stream=sample_rate','-of','csv=p=0',mp4).strip()=='48000'
    print('04 Pratinjau memilih final.wav 48 kHz meski M4A lama masih ada')


if __name__=='__main__':
    cwd = Path.cwd()
    with tempfile.TemporaryDirectory(prefix='uji-v1-') as tmp:
        os.environ['HOME']=os.environ['USERPROFILE']=tmp
        os.chdir(tmp)
        try:
            periksa()
        finally:
            os.chdir(cwd)
