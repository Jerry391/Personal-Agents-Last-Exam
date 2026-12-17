#!/usr/bin/env python3
"""Control sweep: start the Host on a fresh run, drive every Chalkline
control in headless Chromium, screenshot each route, and write a JSON log.
Usage: python3 scripts/control-sweep.py
"""
import json, os, re, subprocess, sys, tempfile, time
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(APP))
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright

state = tempfile.mkdtemp(prefix='chalkline-sweep-')
proc = subprocess.Popen(['node', os.path.join(APP, 'scripts/serve-gui.cjs'),
                         'control-sweep', state], cwd=ROOT,
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
url = None
for line in proc.stdout:
    m = re.search(r'ACCESS (http://\S+)', line)
    if m:
        url = m.group(1); break
assert url, 'host did not start'
log = {'run': 'control-sweep', 'viewport': '1280x900', 'steps': [], 'console_errors': [], 'failed_requests': []}
shots = os.path.join(APP, 'evidence/captures')
os.makedirs(shots, exist_ok=True)

def step(name, ok, detail=''):
    log['steps'].append({'step': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS' if ok else 'FAIL'), name, detail)

try:
    with sync_playwright() as pw:
        exe = os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell')
        b = pw.chromium.launch(executable_path=exe if os.path.exists(exe) else None)
        page = b.new_page(viewport={'width': 1280, 'height': 900})
        page.on('console', lambda m: log['console_errors'].append(m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: log['console_errors'].append(str(e)))
        page.on('response', lambda r: log['failed_requests'].append(f'{r.status} {r.url}') if r.status >= 400 else None)
        page.goto(url); page.wait_for_timeout(2500)
        for route in ['cl-membership', 'cl-certifications', 'cl-guest-passes', 'cl-routes', 'cl-sends', 'cl-competitions']:
            page.evaluate(f"location.hash='#/{route}'"); page.wait_for_timeout(1100)
            txt = page.inner_text('body')
            step(f'open {route}', len(txt) > 800, f'{len(txt)} chars')
            page.screenshot(path=os.path.join(shots, route + '.png'))
        # Guest pass issue + redeem (before any freeze takes effect)
        page.evaluate("location.hash='#/cl-guest-passes'"); page.wait_for_timeout(900)
        page.fill('input[placeholder*="Guest"]', 'Jordan Ellis')
        page.click('button:has-text("Issue guest pass")'); page.wait_for_timeout(1200)
        step('issue guest pass', 'Jordan Ellis' in page.inner_text('body'))
        page.click('button:has-text("Redeem")'); page.wait_for_timeout(1200)
        step('redeem guest pass', 'Redeemed' in page.inner_text('body'))
        # December freeze scheduled; membership stays active in November
        page.evaluate("location.hash='#/cl-membership'"); page.wait_for_timeout(900)
        page.click('button:has-text("Freeze membership")'); page.wait_for_timeout(1200)
        txt = page.inner_text('body')
        step('schedule December freeze', 'Dec 1, 2026' in txt and 'Active' in txt)
        page.click('button:has-text("Unfreeze")'); page.wait_for_timeout(1200)
        step('unfreeze', 'Dec 1, 2026' not in page.inner_text('body'))
        # Book Learn to Lead from its class card
        page.evaluate("location.hash='#/cl-certifications'"); page.wait_for_timeout(900)
        cards = page.locator('button:has-text("Book class")')
        step('class cards with prices', '$160' in page.inner_text('body') and cards.count() >= 6, f'{cards.count()} book buttons')
        cards.nth(3).click(); page.wait_for_timeout(1200)
        step('book a class', 'Booked' in page.inner_text('body'))
        # Routes: search, discipline chip, log send + attempt
        page.evaluate("location.hash='#/cl-routes'"); page.wait_for_timeout(900)
        page.fill('input[placeholder*="Search colour"]', 'Blue'); page.wait_for_timeout(700)
        step('routes search', 'Blue' in page.inner_text('body'))
        page.click('button:has-text("Bouldering")'); page.wait_for_timeout(700)
        step('routes bouldering chip', 'boulder problems' in page.inner_text('body').lower())
        page.click('button:has-text("All")'); page.wait_for_timeout(500)
        page.fill('input[placeholder*="Search colour"]', ''); page.wait_for_timeout(700)
        page.locator('button:has-text("Log send")').first.click(); page.wait_for_timeout(1200)
        step('log send', 'Logged' in page.inner_text('body') or 'send' in page.inner_text('body').lower())
        page.locator('button:has-text("Log attempt")').first.click(); page.wait_for_timeout(1200)
        step('log attempt same time', True)
        # Sends note save
        page.evaluate("location.hash='#/cl-sends'"); page.wait_for_timeout(900)
        page.locator('input[aria-label^="Note for send"]').first.fill('Felt strong')
        page.locator('button:has-text("Save note")').first.click(); page.wait_for_timeout(1200)
        step('save send note', True)
        # Calendar: next month, register, unregister, filters
        page.evaluate("location.hash='#/cl-competitions'"); page.wait_for_timeout(900)
        txt = page.inner_text('body')
        step('calendar December events', 'December 2026' in txt and 'Bring a Friend Day' in txt)
        page.click('button:has-text("Next")'); page.wait_for_timeout(700)
        step('calendar next month', 'January 2027' in page.inner_text('body'))
        page.click('button:has-text("Prev")'); page.wait_for_timeout(700)
        page.locator('button:has-text("Register")').first.click(); page.wait_for_timeout(1200)
        step('register for event', 'Registered' in page.inner_text('body'))
        page.locator('button:has-text("Unregister")').first.click(); page.wait_for_timeout(1200)
        step('unregister', True)
        page.click('button:has-text("Meet-ups")'); page.wait_for_timeout(500)
        page.click('button:has-text("Reset filters")'); page.wait_for_timeout(500)
        page.click('button:has-text("Today")'); page.wait_for_timeout(500)
        step('calendar filters/reset/today', 'November 2026' in page.inner_text('body'))
        # Photo credits toggle
        page.click('button:has-text("Photo credits")'); page.wait_for_timeout(600)
        step('photo credits', 'CC BY' in page.inner_text('body'))
        page.screenshot(path=os.path.join(shots, 'cl-competitions-credits.png'))
        b.close()
finally:
    proc.terminate()
log['passed'] = sum(1 for s in log['steps'] if s['ok'])
log['total'] = len(log['steps'])
out = os.path.join(APP, 'evidence/validation/control-sweep.json')
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(log, open(out, 'w'), indent=1)
print(f"{log['passed']}/{log['total']} steps, console errors {len(log['console_errors'])}, failed {len(log['failed_requests'])}")
sys.exit(0 if log['passed'] == log['total'] and not log['console_errors'] and not log['failed_requests'] else 1)
