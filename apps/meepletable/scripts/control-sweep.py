#!/usr/bin/env python3
"""Control sweep for the MeepleTable GUI on the shared Web Host.

Starts the evidence host (MeepleTable + Mail, cafe-001 seed loaded), then in a
real Chromium: exercises every navigation item, tab, pill, filter, sort,
pagination control and form; checks reload, back/forward and direct route
visits; and verifies one write each way between the GUI and the MCP tools.
Writes evidence/validation/control-sweep.json and screenshots.

Requires: pip install playwright && python3 -m playwright install chromium
Run: python3 apps/meepletable/scripts/control-sweep.py
"""
import asyncio
import json
import os
import subprocess
import sys
import tempfile
import time

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(APP, "..", ".."))
OUT = os.path.join(APP, "evidence", "validation")
SHOTS = os.path.join(OUT, "shots")
checks = []
console_errors = []
failed_requests = []


def check(name, ok, detail=""):
    checks.append({"name": name, "passed": bool(ok), "detail": str(detail)[:300]})
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


def mcp(host, tool, args=None):
    out = subprocess.run(
        ["node", os.path.join(APP, "scripts", "mcp-call.cjs"), host["registry"],
         host["stateDir"], host["run"], tool, json.dumps(args or {})],
        capture_output=True, text=True, timeout=120, cwd=ROOT)
    if out.returncode != 0:
        raise RuntimeError(f"mcp {tool}: {out.stderr[-400:]}")
    return json.loads(out.stdout)


async def wait_text(page, needle=None, absent=None, timeout=90):
    # The host CSP (script-src 'self') blocks wait_for_function string eval;
    # poll innerText from Python instead.
    deadline = time.time() + timeout
    while time.time() < deadline:
        text = await page.evaluate("document.body.innerText")
        if (needle is None or needle in text) and (absent is None or absent not in text):
            return text
        await page.wait_for_timeout(400)
    raise TimeoutError(f"waiting for {needle!r} absent {absent!r}")


async def wait_status(page, needle, timeout=90):
    await wait_text(page, needle, timeout=timeout)


async def main():
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        sys.exit("pip install playwright && python3 -m playwright install chromium")
    os.makedirs(SHOTS, exist_ok=True)
    state = tempfile.mkdtemp(prefix="pale-meepletable-sweep-")
    proc = subprocess.Popen(
        ["node", os.path.join(APP, "scripts", "evidence-host.cjs"), "meepletable-sweep", state],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=ROOT)
    host = None
    try:
        deadline = time.time() + 120
        while time.time() < deadline:
            line = proc.stdout.readline()
            if not line:
                break
            try:
                host = json.loads(line)
                break
            except json.JSONDecodeError:
                print(line.rstrip())
        if not host:
            raise RuntimeError("evidence host did not start")
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(headless=True)
            ctx = await browser.new_context(viewport={"width": 1440, "height": 1000})
            page = await ctx.new_page()
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: console_errors.append(str(e)))
            page.on("requestfailed", lambda r: failed_requests.append(r.url))
            base = host["url"]

            await page.goto(host["accessUrl"], wait_until="domcontentloaded")
            await page.wait_for_selector(".game-row", timeout=60000)
            check("library loads on shared host with game rows", await page.locator(".game-row").count() == 25)
            text = await page.evaluate("document.body.innerText")
            check("no record ids or route ids in library text",
                  "game-0" not in text and "mt-game" not in text and "Synthetic" not in text)
            check("every library row shows a real game picture",
                  await page.locator("img.thumb").count() == 25)
            players_options = await page.evaluate(
                "Array.from(document.querySelectorAll('#f-players option')).map(o => o.textContent)")
            check("players filter writes 1 player", "1 player" in players_options
                  and "1 players" not in players_options, players_options[:3])
            await page.screenshot(path=os.path.join(SHOTS, "library.png"))

            await page.click("[data-complexity='medium']")
            await wait_text(page, "games match", absent="300 games match")
            check("complexity pill filters", True, await page.locator("main p").nth(1).inner_text())
            await page.click("[data-complexity='']")
            await wait_text(page, "300 games match")
            await page.select_option("#f-players", "4")
            await wait_text(page, absent="300 games match")
            check("players filter", True)
            await page.select_option("#f-players", "")
            await wait_text(page, "300 games match")
            await page.select_option("#f-time", "60")
            await wait_text(page, absent="300 games match")
            check("playing-time filter", True)
            await page.select_option("#f-time", "")
            await wait_text(page, "300 games match")
            await page.select_option("#f-category", "Strategy")
            await wait_text(page, absent="300 games match")
            check("category tab filter", True)
            await page.select_option("#f-category", "")
            await page.click("[data-tab='az']")
            await page.click("[data-letter='T']")
            await wait_text(page, "Ticket to Ride")
            check("A/Z tab letter filter", True)
            await page.click("[data-letter='']")
            await page.click("[data-tab='search']")
            await page.fill("#f-query", "Ticket to Ride")
            await page.dispatch_event("#f-query", "change")
            await wait_text(page, "1 game match")
            check("search tab", True)
            await page.click(".game-title")
            await page.wait_for_selector("#incident-form", timeout=60000)
            detail = await page.evaluate("document.body.innerText")
            check("game detail via games.get with copies", "Copy 1" in detail and "TICKET TO RIDE" in detail)
            check("detail shows labels, not raw values",
                  any(x in detail for x in ("Easy", "Medium", "Hard"))
                  and "Available" in detail
                  and "COMPLEXITY medium" not in detail
                  and "COMPLEXITY light" not in detail)
            check("detail shows the game picture",
                  await page.locator("img.detail-photo").count() == 1)
            await page.screenshot(path=os.path.join(SHOTS, "game-detail.png"))
            await page.fill("#incident-note", "One train piece missing at return.")
            await page.click("#incident-form button[type='submit']")
            await wait_status(page, "incident was recorded")
            check("incident report from detail", True)
            await page.click("text=Back to the game library")
            await page.wait_for_selector(".game-row", timeout=60000)
            await page.click("[data-tab='search']")
            await page.fill("#f-query", "")
            await page.dispatch_event("#f-query", "change")
            await wait_text(page, "300 games match")
            await page.click("[data-tab='search']")
            await page.fill("#f-query", "10 Days in Africa")
            await page.dispatch_event("#f-query", "change")
            await wait_text(page, "1 game match")
            await page.click(".game-title")
            await page.wait_for_selector("#incident-form", timeout=60000)
            check("previously unpictured game detail has a real picture",
                  await page.locator("img.detail-photo").count() == 1)
            await page.click("text=Back to the game library")
            await page.wait_for_selector(".game-row", timeout=60000)
            await page.click("[data-tab='search']")
            await page.fill("#f-query", "")
            await page.dispatch_event("#f-query", "change")
            await wait_text(page, "300 games match")
            await page.select_option("#f-sort", "az")
            await page.wait_for_timeout(500)
            first = await page.locator(".game-title").first.inner_text()
            check("sort A to Z", first[0].isdigit() or first.startswith("A"), first)
            await page.click("#page-next")
            await wait_text(page, "Page 2 of")
            check("pagination next", True)
            await page.click("#page-prev")
            await wait_text(page, "Page 1 of")
            check("pagination previous", True)
            for _ in range(11):
                await page.click("#page-next")
                await page.wait_for_timeout(250)
            await wait_text(page, "Page 12 of")
            check("last library page rows all show real pictures",
                  await page.locator("img.thumb").count() ==
                  await page.locator(".game-row").count())
            for _ in range(11):
                await page.click("#page-prev")
                await page.wait_for_timeout(150)
            await wait_text(page, "Page 1 of")
            await page.locator("[data-hold]").first.click()
            await wait_status(page, "is held for your group")
            check("hold a copy from library", True)

            await page.click("text=Reservations")
            await page.wait_for_selector("#reserve-form", timeout=60000)
            await page.screenshot(path=os.path.join(SHOTS, "reserve.png"))
            reserve_text = await page.evaluate("document.body.innerText")
            check("other groups' reservations are read-only",
                  "Another group — read only" in reserve_text
                  and "Your group" in reserve_text and "Confirmed" in reserve_text)
            own_rows = await page.locator(".row-card", has_text="Your group").count()
            check("cancel/check-in only on own reservations",
                  await page.locator("[data-cancel]").count() == own_rows
                  and await page.locator("[data-checkin]").count() == own_rows,
                  f"own={own_rows}")
            # A refused reservation must keep every chosen field.
            await page.fill("#r-date", "2026-11-25")
            await page.select_option("#r-time", "19:00")
            await page.select_option("#r-size", "6")
            await page.select_option("#r-game", "azul")
            await page.click("#reserve-form button[type='submit']")
            await wait_status(page, "does not fit")
            kept = await page.evaluate(
                "[document.querySelector('#r-date').value,"
                " document.querySelector('#r-time').value,"
                " document.querySelector('#r-size').value,"
                " document.querySelector('#r-game').value]")
            check("refused reservation keeps form values",
                  kept == ["2026-11-25", "19:00", "6", "azul"], kept)
            await page.fill("#r-date", "2026-12-20")
            await page.select_option("#r-time", "18:00")
            await page.select_option("#r-size", "4")
            await page.select_option("#r-game", "ticket-to-ride")
            await page.click("#reserve-form button[type='submit']")
            await wait_status(page, "Reserved")
            check("reserve table from GUI", True, await page.locator(".status").inner_text())
            found = mcp(host, "meepletable.reservations.list", {"status": "confirmed", "limit": 500})
            gui_res = [r for r in found["items"] if r["starts_at"] == "2026-12-20T18:00:00-08:00" and r["group_size"] == 4]
            check("GUI reservation visible over MCP", len(gui_res) >= 1, gui_res[0]["starts_at"] if gui_res else "none")

            await page.click("text=Waitlist")
            await page.wait_for_selector("#waitlist-form", timeout=60000)
            waitlist_text = await page.evaluate("document.body.innerText")
            check("other groups' waitlist entries are read-only",
                  "Another group — read only" in waitlist_text
                  and "Waiting" in waitlist_text)
            own_wait = await page.locator(".row-card", has_text="Your group").count()
            check("leave only on own waitlist entries",
                  await page.locator("[data-leave]").count() == own_wait,
                  f"own={own_wait}")
            await page.select_option("#w-size", "3")
            await page.select_option("#w-game", "azul")
            await page.click("#waitlist-form button[type='submit']")
            await wait_status(page, "on the waitlist")
            check("waitlist join from GUI", True)
            await page.screenshot(path=os.path.join(SHOTS, "waitlist.png"))
            # MCP write, then GUI must show it.
            games = mcp(host, "meepletable.games.list", {"query": "Dixit"})
            dixit = games["items"][0]
            joined = mcp(host, "meepletable.waitlist.join", {"group_size": 5, "game_id": dixit["id"]})
            check("waitlist join over MCP", joined.get("status") == "committed", joined.get("status"))
            await page.reload(wait_until="domcontentloaded")
            await page.wait_for_selector("#waitlist-form", timeout=60000)
            await wait_text(page, "Party of 5")
            check("MCP waitlist entry visible in GUI after reload", True)
            row = page.locator(".row-card", has_text="Party of 5").filter(has_text="Dixit")
            await row.locator("[data-leave]").click()
            await wait_status(page, "Removed from the waitlist")
            check("waitlist leave from GUI", True)

            await page.click("text=Session")
            await page.wait_for_selector("text=READY TO CHECK IN", timeout=60000)
            session_text = await page.evaluate("document.body.innerText")
            check("other groups' bookings are read-only on session page",
                  "Another group — read only" in session_text)
            own_ready = await page.locator(".row-card", has_text="Your group").count()
            check("check-in only on own bookings",
                  await page.locator("[data-checkin]").count() == own_ready,
                  f"own={own_ready}")
            await page.locator("[data-checkin]").first.click()
            await wait_status(page, "Checked in")
            await page.wait_for_selector("[data-extend]", timeout=60000)
            check("check in from GUI", True)
            await page.screenshot(path=os.path.join(SHOTS, "session.png"))
            await page.locator("[data-extend]").first.click()
            await wait_status(page, "extended by 30 minutes")
            check("extend session from GUI", True)
            await page.locator("[data-end]").first.click()
            await wait_status(page, "Session ended")
            check("end session from GUI", True)

            await page.reload(wait_until="domcontentloaded")
            await page.wait_for_selector("text=Your Session", timeout=60000)
            check("reload returns same view", True)
            await page.click("text=Waitlist")
            await wait_text(page, "CURRENTLY WAITING")
            await page.click("text=Session")
            await wait_text(page, "READY TO CHECK IN")
            await page.go_back()
            await wait_text(page, "CURRENTLY WAITING")
            check("back navigation", True)
            await page.go_forward()
            await wait_text(page, "READY TO CHECK IN")
            check("forward navigation", True)
            await page.click("text=New arrivals")
            await page.wait_for_selector(".game-row", timeout=60000)
            await page.wait_for_timeout(500)
            sort_value = await page.evaluate("document.querySelector('#f-sort').value")
            check("footer New arrivals opens New Arrivals sort", sort_value == "new", sort_value)
            for route, needle in [("mt-game-library", "GAME LIBRARY"), ("mt-game-detail/ticket-to-ride", "TICKET TO RIDE"),
                                  ("mt-reserve-table", "MAKE A RESERVATION"), ("mt-waitlist", "CURRENTLY WAITING"),
                                  ("mt-session", "READY TO CHECK IN")]:
                await page.goto(f"{base}/#/{route}", wait_until="domcontentloaded")
                await wait_text(page, needle)
                check(f"direct link {route}", True)
            await page.click("#refresh")
            await wait_status(page, "Refreshed")
            check("refresh control", True)
            check("no console errors", not console_errors, console_errors[:3])
            check("no failed requests", not failed_requests, failed_requests[:3])
            await browser.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()
    result = {"run": "meepletable-sweep", "seed": "dataset/seeds/cafe-001.json",
              "viewport": "1440x1000", "checks": checks,
              "passed": all(c["passed"] for c in checks),
              "console_errors": console_errors, "failed_requests": failed_requests}
    with open(os.path.join(OUT, "control-sweep.json"), "w") as f:
        json.dump(result, f, indent=2)
    print(f"{sum(c['passed'] for c in checks)}/{len(checks)} checks passed")
    if not result["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
