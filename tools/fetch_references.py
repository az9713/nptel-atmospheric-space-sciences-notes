"""Check linked institutional sources; keep full captures private."""
import concurrent.futures
import hashlib
import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work' / 'references'


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'StudyEdition/1.0'})
    record = dict(url=url, retrieved_utc=datetime.now(timezone.utc).isoformat())
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            raw = response.read()
            record.update(status=response.status, final_url=response.url,
                          sha256=hashlib.sha256(raw).hexdigest())
            stem = hashlib.sha256(url.encode()).hexdigest()[:16]
            if 'html' in response.headers.get('Content-Type', ''):
                soup = BeautifulSoup(raw, 'html.parser')
                for tag in soup.select('script,style,nav,footer,header'):
                    tag.decompose()
                title = soup.title.get_text(' ', strip=True) if soup.title else ''
                record['title'] = title
                (WORK / f'{stem}.txt').write_text(soup.get_text(' ', strip=True), encoding='utf-8')
            else:
                (WORK / f'{stem}.bin').write_bytes(raw)
    except Exception as error:
        record.update(status='unavailable', error=str(error))
    return record


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    urls = set()
    for path in list((ROOT / 'chapters').glob('*.md')) + list(ROOT.glob('*.md')):
        for url in re.findall(r'\]\((https?://[^)\s]+)\)', path.read_text(encoding='utf-8')):
            if urlsplit(url).netloc not in ('www.youtube.com', 'github.com', 'az9713.github.io'):
                urls.add(url)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(fetch, sorted(urls)))
    (ROOT / 'validation/references.json').write_text(json.dumps(rows, indent=2)+'\n', encoding='utf-8')
    for row in rows:
        print(row['status'], row['url'])


if __name__ == '__main__':
    main()
