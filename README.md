# Atmospheric and Space Sciences: independent study notes

[Read the online edition](https://az9713.github.io/nptel-atmospheric-space-sciences-notes/)

[![Preview of the dark-mode study reader](validation/screenshots/index-1440.png)](https://az9713.github.io/nptel-atmospheric-space-sciences-notes/)

Original study notes following Prof. M. V. Sunil Krishna's IIT Roorkee / NPTEL [Introduction to Atmospheric and Space Sciences playlist](https://www.youtube.com/playlist?list=PLLy_2iUCG87C37ThJ4x4VgwDkMLupSBFy).

- All 60 numbered lectures mapped into 18 explanatory chapters; two promotional entries inventoried separately.
- Approximately 33,000 manuscript words, with derivations, numerical examples, limitations, and 108 fully worked exercises.
- Eighteen standard-library Python laboratories, six original scientific figures, and three interactive model experiments.
- Offline reader with local MathJax, chapter search, timestamp links, collapsible solutions, code copying, mobile navigation, and print expansion.

Open `index.html` directly for the offline reader. No server or remote font/script is required.

## Evidence and review scope

Manual English caption tracks were acquired for all 60 lectures. Caption inspection used five distributed windows per lecture plus targeted checks; full sequential reading of all caption text and a comprehensive audiovisual audit were not performed. This is a course-topic study edition, not a certified reproduction of every lecture example, slide, or equation. The chapter derivations, examples, solutions, figures, and code are original teaching constructions.

Scientific review was self-review, supported by numerical, structural, reference, and browser checks. No independent editorial acceptance is claimed. These chapters are more compact than the longer textbook chapters in some earlier NPTEL/Stanford editions; see [validation/parity.json](validation/parity.json).

Raw captions and acquisition captures remain local under ignored `work/`. No recordings, slides, or full caption transcripts are published. The source and artifact manifests retain provenance, timing, and hashes. [The evidence map](https://az9713.github.io/nptel-atmospheric-space-sciences-notes/source-map.html) explains coverage, including caption-tail limitations.

## Rebuild and verify

Use Python 3.11 or newer:

```text
python -m pip install -r requirements.txt
python tools/build.py
python tools/check.py
python -m playwright install chromium
python tools/browser_check.py
```

On Windows, an installed Edge executable can be selected:

```text
python tools/browser_check.py --chrome "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
```

Each laboratory runs independently, for example `python labs/ch13.py`. Labs use only the standard library and accept no external data. To regenerate the original figures, install `requirements-figures.txt` and run `python tools/make_figures.py`. Figure generation is optional for rebuilding the reader because SVG and PNG outputs are committed.

Source acquisition is a separate optional step using `yt-dlp` and the original playlist inventory. It downloads captions only. `tools/make_ir.py` refreshes the inspected-span ledger from private reading records; the committed ledger is sufficient to rebuild the public reader without those records.

## Validation records

[Structural and numerical checks](validation/checks.json), [browser checks](validation/browser.json), [scientific self-review](validation/editorial-review.json), [reference retrievals](validation/references.json), and [production workflow](WORKFLOW.md) document the actual checks and their limits. GitHub Actions repeats the public-source, laboratory, and desktop/mobile browser checks before publishing.

[Live publication verification](validation/publication.json) records served-file hashes against the initial release commit. [Live browser checks](validation/browser-live.json) cover all 23 pages at desktop and phone widths. [Cleanup](validation/cleanup.json) records zero retained videos and verified private caption archives. To verify a later deployed commit, run `python tools/verify_live.py --commit COMMIT --output work/latest-publication.json` after its deployment succeeds.

The source course belongs to its creators. This independent edition is not endorsed by IIT Roorkee or NPTEL. The bundled MathJax runtime and extension retain their [license](assets/mathjax-LICENSE).
