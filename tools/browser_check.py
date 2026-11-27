"""Rendered math, navigation, controls, and offline desktop/mobile checks."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from check_math_layout import MEASURE_LAYOUT

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base-url')
    parser.add_argument('--chrome')
    args = parser.parse_args()
    pages = sorted(ROOT.glob('*.html'))
    failures, rows, runtime_errors, requests = [], [], [], []
    screenshots = ROOT / 'validation/screenshots'
    screenshots.mkdir(exist_ok=True)

    def target(name):
        return args.base_url.rstrip('/') + '/' + name if args.base_url else (ROOT / name).as_uri()

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.chrome,
                                    ignore_default_args=['--hide-scrollbars'])
        for width, height in ((1440, 1000), (390, 844)):
            page = browser.new_page(viewport=dict(width=width, height=height))
            page.on('pageerror', lambda error: runtime_errors.append(str(error)))
            page.on('requestfailed', lambda request: requests.append(dict(url=request.url, failure=request.failure)))
            for path in pages:
                response = page.goto(target(path.name), wait_until='load')
                if response and not response.ok:
                    failures.append(f'{path.name}: HTTP {response.status}')
                page.evaluate('() => MathJax.startup.promise.then(() => undefined)')
                result = page.evaluate(MEASURE_LAYOUT)
                result.update(page=path.name, width=width)
                rows.append(result)
                if result['mathErrors'] or result['unhiddenInlineScrollers'] or result['blockedOverflow'] or result['pageOverflow']:
                    failures.append(result)
                if path.stem.startswith('ch') and not result['rendered']:
                    failures.append(f'{path.name}: mathematics not rendered')
                if page.locator('img').count():
                    if not page.locator('img').evaluate_all('(images)=>images.every(i=>i.complete&&i.naturalWidth>0)'):
                        failures.append(f'{path.name}: image failed')
                if (width == 1440 and path.name in ('index.html', 'ch04.html', 'ch13.html')) or (width == 390 and path.name == 'ch17.html'):
                    page.screenshot(path=str(screenshots / f'{path.stem}-{width}.png'))
                if width == 1440 and path.name in ('ch04.html', 'ch11.html', 'ch16.html'):
                    page.locator('article h2').nth(2).scroll_into_view_if_needed()
                    page.screenshot(path=str(screenshots / f'{path.stem}-body-{width}.png'))
            page.goto(target('index.html'))
            page.locator('#search').fill('Debye')
            visible = page.locator('.chapter-card:visible').count()
            if visible != 1:
                failures.append(f'search expected one chapter, got {visible}')
            if width == 390:
                page.locator('#menu').click()
                if page.locator('#menu').get_attribute('aria-expanded') != 'true':
                    failures.append('mobile contents control failed')
            page.goto(target('ch04.html'))
            page.locator('#solutions').click()
            if page.locator('article details:not([open])').count():
                failures.append('open solutions control failed')
            page.locator('#solutions').click()
            if page.locator('article details[open]').count():
                failures.append('close solutions control failed')
            page.evaluate("() => window.dispatchEvent(new Event('beforeprint'))")
            if page.locator('details:not([open])').count():
                failures.append('print does not expand all disclosures')
            page.evaluate("() => window.dispatchEvent(new Event('afterprint'))")
            page.goto(target('laboratory.html'))
            if '5.678' not in page.locator('[data-lab=column] output').inner_text():
                failures.append('column calculator initial value')
            page.locator('#column-temperature').evaluate("element=>{element.value='290';element.dispatchEvent(new Event('input',{bubbles:true}));}")
            if '5.881' not in page.locator('[data-lab=column] output').inner_text():
                failures.append('column calculator input behavior')
            if '30.00' not in page.locator('[data-lab=mirror] output').inner_text():
                failures.append('mirror calculator initial value')
            if '0.347' not in page.locator('[data-lab=chapman] output').inner_text():
                failures.append('Chapman calculator initial value')
            page.close()
        browser.close()
    failures += runtime_errors
    failures += requests
    result = dict(status='passed' if not failures else 'failed',
                  context='live' if args.base_url else 'offline file reader',
                  page_viewport_checks=len(rows), failures=failures, pages=rows)
    filename = 'browser-live.json' if args.base_url else 'browser.json'
    (ROOT / 'validation' / filename).write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(json.dumps(dict(status=result['status'], page_viewport_checks=len(rows), failures=failures)))
    return bool(failures)


if __name__ == '__main__':
    raise SystemExit(main())
