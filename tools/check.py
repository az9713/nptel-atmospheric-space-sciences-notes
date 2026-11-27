"""Check source coverage, references, links, labs, and deterministic build."""
import argparse
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-rebuild', action='store_true')
    args = parser.parse_args()
    failures, checks, laboratory_results = [], [], []

    def require(condition, description):
        checks.append(description)
        if not condition:
            failures.append(description)

    plan = json.loads((ROOT / 'plan/outline.json').read_text(encoding='utf-8'))
    manifest = json.loads((ROOT / 'source-manifest.json').read_text(encoding='utf-8'))
    require(len(manifest['recordings']) == 62, '62 exact playlist entries')
    lectures = [r for r in manifest['recordings'] if r['lecture']]
    require(sorted(r['lecture'] for r in lectures) == list(range(1, 61)), '60 distinct numbered lectures')
    require(all(r['status'] == 'acquired' for r in manifest['recordings']), 'caption acquisition for all entries')
    assignments = Counter(n for c in plan for n in c['lectures'])
    require(assignments == Counter(range(1, 61)), 'every lecture assigned exactly once')
    require(len(plan) == 18, '18 planned chapters')
    by_video = {r['id']: r for r in manifest['recordings']}
    chapter_counts = []
    for chapter in plan:
        stem = chapter['id']
        path = ROOT / 'chapters' / f'{stem}.md'
        require(path.exists(), f'{stem} manuscript exists')
        if not path.exists():
            continue
        source = path.read_text(encoding='utf-8')
        require(len(re.findall(r'^### Exercise \d+', source, re.M)) == 6, f'{stem} six exercises')
        require(source.count('<summary>Worked solution</summary>') == 6, f'{stem} six worked solutions')
        require('## Source and model boundaries' in source, f'{stem} evidence boundaries')
        require('laboratory' in source.lower(), f'{stem} implementation connected to prose')
        require(not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', source), f'{stem} no control-character corruption')
        require(source.count('$$') % 2 == 0, f'{stem} display-math delimiters')
        for video_id, timestamp in re.findall(r'watch\?v=([\w-]+)&t=(\d+)s', source):
            record = by_video.get(video_id)
            require(record is not None and record['lecture'] in chapter['lectures'],
                    f'{stem} timestamp source {video_id} belongs to chapter')
            if record:
                require(0 <= int(timestamp) <= record['duration_seconds'], f'{stem} timestamp {timestamp} in duration')
        words = len(re.findall(r'\b[\w-]+\b', source))
        chapter_counts.append(dict(chapter=stem, words=words, exercises=6))
        lab = ROOT / 'labs' / f'{stem}.py'
        require(lab.exists(), f'{stem} lab exists')
        if lab.exists():
            result = subprocess.run([sys.executable, str(lab)], capture_output=True,
                                    text=True, encoding='utf-8', timeout=30)
            require(result.returncode == 0, f'{stem} fresh-process lab passes')
            laboratory_results.append(dict(chapter=stem, sha256=sha(lab),
                                           exit_code=result.returncode,
                                           result=json.loads(result.stdout) if result.returncode == 0 else result.stderr))
    for record in manifest['recordings']:
        archive = ROOT / record['local_archive']
        if archive.exists():
            normalized = gzip.decompress(archive.read_bytes())
            require(hashlib.sha256(normalized).hexdigest() == record['normalized_sha256'],
                    f'private caption archive digest {record["id"]}')
    html_pages = sorted(ROOT.glob('*.html'))
    require(len(html_pages) == 23, '23 generated reader pages')
    soups = {path: BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser') for path in html_pages}
    for path, soup in soups.items():
        require(soup.html.get('lang') == 'en' and soup.title is not None, f'{path.name} language and title')
        require(len(soup.select('h1')) == 1, f'{path.name} one primary heading')
        require(soup.select_one('meta[name=viewport]') is not None, f'{path.name} mobile viewport')
        require(not soup.select('iframe, script[src^="http"]'), f'{path.name} no remote runtime or iframe')
        require(all(image.get('alt') for image in soup.select('img')), f'{path.name} image alternative text')
        ids = [tag['id'] for tag in soup.select('[id]')]
        require(len(ids) == len(set(ids)), f'{path.name} unique element ids')
        for tag in soup.select('[href], [src]'):
            value = tag.get('href', tag.get('src', ''))
            split = urlsplit(value)
            if split.scheme or split.netloc or value.startswith('data:'):
                require(split.scheme in ('http', 'https', 'data', 'mailto'), f'{path.name} safe URL scheme')
                continue
            target = (path.parent / unquote(split.path)).resolve() if split.path else path
            require(target.is_relative_to(ROOT) and target.exists(), f'{path.name} local target {value}')
            if split.fragment and target in soups:
                require(soups[target].find(id=unquote(split.fragment)) is not None,
                        f'{path.name} anchor {value}')
    if not args.no_rebuild:
        with tempfile.TemporaryDirectory(prefix='atmosphere-source-free-') as folder:
            copy = Path(folder)
            for directory in ('assets', 'chapters', 'labs', 'plan', 'tools'):
                shutil.copytree(ROOT / directory, copy / directory,
                                ignore=shutil.ignore_patterns('__pycache__'))
            for name in ('source-manifest.json', 'overview.md', 'source-map.md',
                         'study-guide.md', 'references.md', 'laboratory.md'):
                shutil.copy2(ROOT / name, copy / name)
            result = subprocess.run([sys.executable, str(copy / 'tools/build.py')], capture_output=True,
                                    text=True, encoding='utf-8', timeout=60)
            require(result.returncode == 0, 'source-free rebuild succeeds without work/')
            for path in html_pages + [ROOT / 'book.json', ROOT / 'artifact-manifest.json']:
                require((copy / path.name).exists() and sha(path) == sha(copy / path.name),
                        f'byte-identical source-free rebuild {path.name}')
    results = dict(status='passed' if not failures else 'failed', check_count=len(checks),
                   failures=failures, chapters=chapter_counts,
                   total_words=sum(c['words'] for c in chapter_counts),
                   laboratories=laboratory_results,
                   review_scope='Structural and numerical checks; scientific self-review is separately documented.')
    (ROOT / 'validation/checks.json').write_text(json.dumps(results, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(json.dumps(dict(status=results['status'], checks=len(checks), failures=failures,
                          total_words=results['total_words'], laboratories=len(laboratory_results))))
    return bool(failures)


if __name__ == '__main__':
    raise SystemExit(main())
