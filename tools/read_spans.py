"""Print distributed caption windows for human/AI inspection, with exact locators.

This selects evidence; it does not claim full sequential transcript reading.
"""
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / 'source-manifest.json').read_text(encoding='utf-8'))
start, finish = map(int, sys.argv[1:3])
for record in manifest['recordings']:
    number = record['lecture']
    if number is None or not start <= number <= finish:
        continue
    events = json.loads(gzip.decompress((ROOT / record['local_archive']).read_bytes()))
    print(f'\nLECTURE {number}: {record["title"]} ({record["word_count"]} words)')
    duration = record['duration_seconds']
    # Five sequential windows: introduction, quarter points, and conclusion.
    selected = []
    for fraction in [0.02, 0.24, 0.47, 0.70, 0.90]:
        target = duration * fraction
        index = next((i for i, e in enumerate(events) if e['start'] >= target), len(events)-1)
        words = 0
        window = []
        while index < len(events) and words < 85:
            event = events[index]
            window.append(event)
            words += len(event['text'].split())
            index += 1
        selected.append(dict(start=window[0]['start'], end=window[-1]['end'], events=window))
        print(f'[{window[0]["start"]:.1f}–{window[-1]["end"]:.1f}s] ' + ' '.join(e['text'] for e in window))
    path = ROOT / 'work' / 'reading' / f'lecture-{number:02d}.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(dict(lecture=number, method='distributed selected caption spans; not full sequential reading',
                                  caption_sha256=record['normalized_sha256'], windows=selected), indent=2), encoding='utf-8')
