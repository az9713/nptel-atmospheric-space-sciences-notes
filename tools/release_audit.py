"""Inspect staged public paths and high-confidence private-data patterns."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    names = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    names = [name for name in names if name]
    failures = []
    for name in names:
        path = ROOT / name
        if (name.startswith(('work/', '.venv/', '__pycache__/'))
                or path.suffix.lower() in ('.mp4', '.webm', '.mkv', '.m4a', '.json3', '.gz')
                or name in ('README.txt', 'HANDOFF.md', 'playlist.raw.json', 'work-acquisition.log')):
            failures.append(f'private or acquisition path staged: {name}')
        if path.suffix == '.png':
            continue
        text = path.read_text(encoding='utf-8')
        if re.search(r'(?:[A-Z]:[/\\]Users[/\\]|gh[pousr]_[A-Za-z0-9]{25,}|sk-[A-Za-z0-9]{24,})', text):
            failures.append(f'possible private path or credential in {name}')
    artifacts = json.loads((ROOT / 'artifact-manifest.json').read_text(encoding='utf-8'))
    for artifact in artifacts['artifacts']:
        value = hashlib.sha256((ROOT / artifact['path']).read_bytes()).hexdigest()
        if value != artifact['sha256']:
            failures.append(f'artifact digest mismatch: {artifact["path"]}')
    result = dict(status='passed' if not failures else 'failed', public_file_count=len(names),
                  failures=failures, private_evidence_excluded=True,
                  credential_scan='high-confidence patterns; not a complete secret-detection guarantee')
    (ROOT / 'validation/release-audit.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(json.dumps(result))
    return bool(failures)


if __name__ == '__main__':
    raise SystemExit(main())
