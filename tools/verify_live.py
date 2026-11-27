"""Verify served public files against an exact committed Git tree."""
import argparse
import concurrent.futures
import hashlib
import io
import json
import subprocess
import tarfile
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--commit', default='HEAD')
    parser.add_argument('--base-url', default='https://az9713.github.io/nptel-atmospheric-space-sciences-notes/')
    parser.add_argument('--output', default='validation/publication.json', help='Receipt path relative to the project')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', args.commit], cwd=ROOT).decode().strip()
    archive = subprocess.check_output(['git', 'archive', '--format=tar', commit], cwd=ROOT)
    files = []
    with tarfile.open(fileobj=io.BytesIO(archive)) as tree:
        for member in tree.getmembers():
            if member.isfile() and not member.name.startswith('.'):
                files.append((member.name, tree.extractfile(member).read()))

    def verify(item):
        name, expected = item
        url = args.base_url.rstrip('/') + '/' + urllib.parse.quote(name) + '?release=' + commit[:12]
        try:
            with urllib.request.urlopen(url, timeout=40) as response:
                actual = response.read()
                return dict(path=name, status=response.status,
                            matches_commit=actual == expected,
                            sha256=hashlib.sha256(actual).hexdigest())
        except Exception as error:
            return dict(path=name, status='unavailable', matches_commit=False, error=str(error))

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(verify, files))
    private_checks = []
    for name in ('HANDOFF.md', 'README.txt', 'work/captions/02-ZKgSU0f2tmY.txt'):
        url = args.base_url.rstrip('/') + '/' + name
        try:
            with urllib.request.urlopen(url, timeout=20) as response:
                status = response.status
        except urllib.error.HTTPError as error:
            status = error.code
        private_checks.append(dict(path=name, status=status, correctly_unpublished=status == 404))
    failures = [row for row in rows if not row['matches_commit']]
    failures += [row for row in private_checks if not row['correctly_unpublished']]
    result = dict(status='passed' if not failures else 'failed',
                  verified_commit=commit, base_url=args.base_url,
                  checked_utc=datetime.now(timezone.utc).isoformat(),
                  public_files_checked=len(rows), failures=failures,
                  private_path_checks=private_checks, files=rows)
    output = (ROOT / args.output).resolve()
    if not output.is_relative_to(ROOT):
        raise ValueError('Receipt path must stay in this project')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'files'}))
    return bool(failures)


if __name__ == '__main__':
    raise SystemExit(main())
