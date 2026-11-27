"""Acquire captions only; retain private evidence and public provenance."""
import concurrent.futures
import gzip
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'


def acquire(item):
    position, entry = item
    video_id = entry['id']
    folder = WORK / 'captions'
    folder.mkdir(parents=True, exist_ok=True)
    pattern = str(folder / f'{position:02d}-{video_id}.%(ext)s')
    existing = list(folder.glob(f'{position:02d}-{video_id}.en-*.json3'))
    if not existing:
        command = ['yt-dlp', '--no-warnings', '--no-progress',
                   '--skip-download', '--write-subs', '--write-auto-subs',
                   '--sub-langs', 'en-6UJrWS5jR_I,en', '--sub-format', 'json3',
                   '--no-playlist', '-o', pattern, entry['url']]
        result = subprocess.run(command, capture_output=True, text=True,
                                encoding='utf-8', errors='replace', timeout=150)
        (WORK / f'acquire-{position:02d}.log').write_text(
            result.stdout + result.stderr, encoding='utf-8')
    manual = list(folder.glob(f'{position:02d}-{video_id}.en-6UJrWS5jR_I.json3'))
    automatic = list(folder.glob(f'{position:02d}-{video_id}.en.json3'))
    candidates = manual or automatic
    match = re.search(r'Lec\s*(\d+)', entry['title'])
    record = dict(id=video_id, playlist_position=position,
                  lecture=int(match[1]) if match else None,
                  title=entry['title'], url=f'https://www.youtube.com/watch?v={video_id}',
                  duration_seconds=entry.get('duration'),
                  role='lecture' if match else 'promo', status='blocked')
    if candidates:
        path = candidates[0]
        raw = path.read_bytes()
        data = json.loads(raw)
        events = []
        for event in data.get('events', []):
            value = ''.join(s.get('utf8', '') for s in event.get('segs', []))
            value = re.sub(r'\s+', ' ', value).strip()
            if value:
                start = event.get('tStartMs', 0) / 1000
                end = start + event.get('dDurationMs', 0) / 1000
                events.append(dict(start=start, end=end, text=value))
        name = f'{position:02d}-{video_id}'
        normalized = json.dumps(events, ensure_ascii=False).encode('utf-8')
        with gzip.GzipFile(str(folder / f'{name}.json.gz'), 'wb', mtime=0) as out:
            out.write(normalized)
        lines = [f'[{int(e["start"])//60:02d}:{int(e["start"])%60:02d}] {e["text"]}' for e in events]
        (folder / f'{name}.txt').write_text('\n'.join(lines), encoding='utf-8')
        record.update(status='acquired', caption_kind='manual' if manual else 'automatic',
                      caption_language=path.stem.split('.')[-1],
                      raw_sha256=hashlib.sha256(raw).hexdigest(),
                      normalized_sha256=hashlib.sha256(normalized).hexdigest(),
                      event_count=len(events), word_count=sum(len(e['text'].split()) for e in events),
                      caption_first_seconds=events[0]['start'], caption_last_seconds=events[-1]['end'],
                      local_archive=f'work/captions/{name}.json.gz',
                      coverage=dict(identity='full', textual='substantial', visual='not-reviewed',
                                    audio='not-reviewed', citation='timestamp-addressable'))
    print(f'{position:02d}: {record["status"]} {entry["title"]}', flush=True)
    return record


def main():
    WORK.mkdir(exist_ok=True)
    playlist = json.loads((ROOT / 'playlist.raw.json').read_text(encoding='utf-8-sig'))
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        records = list(pool.map(acquire, enumerate(playlist['entries'], 1)))
    manifest = dict(title=playlist['title'],
                    playlist_url='https://www.youtube.com/playlist?list=PLLy_2iUCG87C37ThJ4x4VgwDkMLupSBFy',
                    lecturer='Prof. M. V. Sunil Krishna', institution='IIT Roorkee',
                    retrieved_utc=datetime.now(timezone.utc).isoformat(),
                    method='yt-dlp captions only; no recording downloaded', recordings=records)
    manifest['sources'] = [dict(id=r['id'], input=r['url'], status=r['status'],
                                coverage=r.get('coverage', {}), role=r['role']) for r in records]
    (ROOT / 'source-manifest.json').write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
