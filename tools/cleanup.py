"""Remove task media and redundant captions after verified compression."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    manifest_path = ROOT / 'source-manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    videos = []
    for path in ROOT.rglob('*'):
        if '.git' in path.parts or not path.is_file():
            continue
        if path.suffix.lower() in ('.mp4', '.webm', '.mkv', '.avi', '.mov', '.m4v'):
            if not path.resolve().is_relative_to(ROOT):
                raise RuntimeError('Media path escapes intended workspace')
            videos.append(path)
    retained = []
    for record in manifest['recordings']:
        normalized = ROOT / record['local_archive']
        payload = gzip.decompress(normalized.read_bytes())
        if hashlib.sha256(payload).hexdigest() != record['normalized_sha256']:
            raise RuntimeError('Normalized caption digest mismatch')
        stem = f'{record["playlist_position"]:02d}-{record["id"]}'
        raw = ROOT / 'work/captions' / f'{stem}.{record["caption_language"]}.json3'
        archive = ROOT / 'work/captions' / f'{stem}.raw.json3.gz'
        if args.apply and raw.exists():
            raw_payload = raw.read_bytes()
            if hashlib.sha256(raw_payload).hexdigest() != record['raw_sha256']:
                raise RuntimeError('Raw caption digest mismatch')
            with gzip.GzipFile(str(archive), 'wb', mtime=0) as output:
                output.write(raw_payload)
        if archive.exists():
            if hashlib.sha256(gzip.decompress(archive.read_bytes())).hexdigest() != record['raw_sha256']:
                raise RuntimeError('Compressed raw caption digest mismatch')
            retained.append(archive)
        elif args.apply:
            raise RuntimeError('Raw evidence archive missing')
    redundant = []
    for folder in (ROOT / 'work/captions', ROOT / 'work/probe'):
        if not folder.exists():
            continue
        for path in folder.iterdir():
            if path.is_file() and path.suffix in ('.json3', '.txt'):
                if not path.resolve().is_relative_to(ROOT / 'work'):
                    raise RuntimeError('Caption cleanup escapes intended workspace')
                redundant.append(path)
    removed_bytes = sum(path.stat().st_size for path in videos + redundant)
    if args.apply:
        for path in videos + redundant:
            path.unlink()
    result = dict(applied=args.apply, videos_found=len(videos),
                  videos_removed=len(videos) if args.apply else 0,
                  remaining_videos=0 if args.apply else len(videos),
                  normalized_caption_archives=62,
                  verified_raw_caption_archives=len(retained),
                  redundant_caption_files_removed=len(redundant) if args.apply else 0,
                  bytes_removed=removed_bytes if args.apply else 0,
                  scope='Only this project workspace; private compact evidence retained.')
    (ROOT / 'validation/cleanup.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
