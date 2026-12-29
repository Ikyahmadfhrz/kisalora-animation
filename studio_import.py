"""Impor cadangan Reitzyyy Studio sebagai draf baru tanpa melewati persetujuan."""
import argparse
import base64
import json
from pathlib import Path
import re
import subprocess
import sys

START = Path(__file__).resolve().parent / 'plugins/animation-2-5d/skills/animation-2-5d/scripts/start.py'
MAX_AUDIO = 20 * 1024 * 1024


def text(value, limit):
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError('Teks tidak valid')
    return ' '.join(value.split())


def choice(values, i):
    if type(i) is not int or not 0 <= i < len(values):
        raise ValueError('Pilihan tokoh atau adegan tidak valid')
    return values[i]


def draft(data):
    scenes = data['scenes']
    if data['version'] != '1.1' or not isinstance(scenes, list) or not 1 <= len(scenes) <= 12:
        raise ValueError('Gunakan cadangan Reitzyyy Studio 1.1 dengan 1–12 adegan')
    hero = data['hero']
    species = choice(['Kucing', 'Kelinci', 'Beruang'], hero['kind'])
    coat = choice(['jingga', 'hijau', 'ungu', 'merah muda', 'biru'], hero['coat'])
    fur = choice(['krem', 'cokelat', 'abu-abu', 'arang'], hero['fur'])
    name = text(hero['name'], 32) or 'Tokoh utama'
    profile = f'{species} dengan bulu {fur}, jaket {coat} dan syal hijau.'
    board = {'pemeran': [['UTAMA', name, profile]], 'lewati': [], 'panel': []}
    lines = []
    for i, s in enumerate(scenes, 1):
        bg = choice(['Senja', 'Pagi', 'Malam'], s['bg'])
        action = choice(['Melambai', 'Berjalan', 'Melompat', 'Bernapas'], s['motion'])
        if type(s['duration']) is not int or not 1 <= s['duration'] <= 12 or type(s['sub']) is not bool:
            raise ValueError('Durasi atau pengaturan subtitle tidak valid')
        line = text(s['line'], 120)
        lines.append(line)
        desc = f"{text(s['name'], 40)}. {bg} di dermaga. {action}. Durasi {s['duration']} detik."
        board['panel'].append([f'{i}A', line, line if s['sub'] else '', desc, 'Kamera tetap', 'Narasi' if data.get('voice') else ''])
    return board, '\n'.join(lines)+'\n'


def audio(data):
    if not data.get('voice'):
        return None
    match = re.fullmatch(r'data:audio/(wav|mp4|mpeg);base64,([A-Za-z0-9+/=]+)', data['voice'])
    if not match:
        raise ValueError('Format rekaman tidak dikenal')
    raw = base64.b64decode(match[2], validate=True)
    if not 0 < len(raw) <= MAX_AUDIO:
        raise ValueError('Ukuran rekaman tidak valid')
    ext = {'wav': 'wav', 'mp4': 'm4a', 'mpeg': 'mp3'}[match[1]]
    return 'voice.'+ext, raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('backup', type=Path)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    if args.backup.stat().st_size > 30_000_000:
        raise ValueError('File melebihi 30 MB')
    data = json.loads(args.backup.read_text(encoding='utf-8'))
    board, script = draft(data)
    voice = audio(data)
    folder = args.folder.expanduser().resolve()
    if folder.exists():
        raise ValueError('Gunakan nama folder baru agar data tidak tertimpa')
    title = text(data['title'], 55) or 'Film baru'
    subprocess.run([sys.executable, str(START), str(folder), '--judul='+title], check=True)
    (folder/'script.txt').write_text(script, encoding='utf-8')
    (folder/'board.json').write_text(json.dumps(board, ensure_ascii=False, indent=2), encoding='utf-8')
    if voice:
        (folder/voice[0]).write_bytes(voice[1])
    print('Draf siap. Periksa naskah, rincian tokoh di board.json dan waktu adegan.')
    print('Tokoh, story.js, persetujuan dan uji mutu tetap mengikuti tools/flow.py.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError, subprocess.CalledProcessError) as err:
        sys.exit(f'Impor gagal. {err}')
