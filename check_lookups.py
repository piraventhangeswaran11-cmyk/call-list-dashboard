"""Check the dashboard against the call list sheet.

Opens index.html in a headless browser, feeds it the sheet's data, and checks:
  - Daniel's 10 rep lookups (see the table in README.md)
  - every one of the 1,200 account cards against its sheet row
  - the My queue "Next call" pointer and queue links

Usage:
  pip install playwright && playwright install chromium
  python check_lookups.py                      # fetch the live sheet
  python check_lookups.py --csv call_list.csv  # use a downloaded copy of the sheet
"""
import argparse, asyncio, csv, io, pathlib, sys, urllib.request
from playwright.async_api import async_playwright

SHEET = ("https://docs.google.com/spreadsheets/d/1H9vqLVXUaT2BrqNIBWfYseCRvuvPppzaH6l1Hznn7p8"
         "/gviz/tq?tqx=out:csv&headers=1&sheet=Call%20list")
PAGE = pathlib.Path(__file__).with_name("index.html").resolve().as_uri()

ap = argparse.ArgumentParser()
ap.add_argument("--csv", help="local copy of the Call list tab")
args = ap.parse_args()
text = open(args.csv, encoding="utf-8").read() if args.csv else urllib.request.urlopen(SHEET).read().decode()
rows = list(csv.DictReader(io.StringIO(text)))
by_id = {r["account_id"]: r for r in rows}
fails = 0

def check(name, ok, detail=""):
    global fails
    fails += not ok
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail and not ok else ""))

async def card(pg):
    return await pg.evaluate("""() => {
      const c = document.querySelector('#result .card');
      if (!c) return {text: document.querySelector('#result').innerText};
      const s = [...c.querySelectorAll('.stat b')].map(x => x.innerText.trim());
      return {rank: s[0], score: s[1], band: s[2], reason: c.querySelector('.reason').innerText.trim(),
              title: c.querySelector('h2').innerText, banner: (c.querySelector('.banner') || {}).innerText || ''};
    }""")

def matches(c, r):
    return (c.get("rank") == "#" + r["priority_rank"] and c.get("score") == r["score"]
            and c.get("band") == r["call_band"] and c.get("reason") == r["reason"].strip()
            and r["account_id"] in c.get("title", ""))

async def lookup(pg, typed):
    await pg.fill("#idBox", typed)
    await pg.press("#idBox", "Enter")
    return await card(pg)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        pg = await browser.new_page()
        await pg.route("**/gviz/**", lambda r: r.fulfill(status=200, body=text, headers={"content-type": "text/csv"}))
        await pg.goto(PAGE)
        await pg.wait_for_selector('#status:has-text("accounts loaded")')

        # Daniel's 10 lookups
        for n, typed, acc in [(1, "ACC-10001", "ACC-10001"), (2, "ACC-10587", "ACC-10587"), (3, "ACC-11200", "ACC-11200"),
                              (4, " ACC-10342", "ACC-10342"), (5, "acc-10918", "ACC-10918")]:
            check(f"{n}. {typed!r}", matches(await lookup(pg, typed), by_id[acc]))
        c = await lookup(pg, "ACC-11347")
        check("6. ACC-11347 shows 'not in the list'", "isn't in the Q3 call list" in c.get("text", ""))

        pick = next(r for r in rows if r["workspace_name"] == "Campus Clubs")
        await pg.fill("#nameBox", f"Campus Clubs · {pick['account_id']} · {pick['rep_owner']}")
        await pg.press("#nameBox", "Enter")
        check("7. pick by name", matches(await card(pg), pick))

        school = min((r for r in rows if r["domain_type"] in ("university", "k12_school")), key=lambda r: int(r["priority_rank"]))
        await pg.click("#schoolBtn")
        c = await card(pg)
        check(f"8. top school account (#{school['priority_rank']})", matches(c, school) and "student sign-ups" in c["reason"])

        await pg.click("#callNowBtn")
        shown = await pg.eval_on_selector_all("#list tbody tr", "trs => trs.map(t => t.dataset.id)")
        want = [r["account_id"] for r in sorted(rows, key=lambda r: int(r["priority_rank"])) if r["call_band"] == "Call now"]
        check(f"9. Call now filter ({len(want)} accounts, in rank order)", shown == want)

        paying = next(r for r in rows if r["call_band"] == "Already paying")
        c = await lookup(pg, paying["account_id"])
        check(f"10. paying account {paying['account_id']}", matches(c, paying) and "Already a customer" in c["banner"])

        # Every account
        bad = [r["account_id"] for r in rows if not matches(await lookup(pg, r["account_id"]), r)]
        check(f"all {len(rows)} cards match the sheet", not bad, ", ".join(bad[:5]))
        check("no blank score or reason", all(r["score"] and r["reason"] for r in rows))

        # My queue: next call is always the highest-ranked account not yet ticked
        rep = "Sofia Marquez"
        await pg.goto(PAGE + "?band=Call+now&rep=Sofia+Marquez")
        await pg.wait_for_selector(".nextbar")
        queue = [r["account_id"] for r in sorted(rows, key=lambda r: int(r["priority_rank"]))
                 if r["call_band"] == "Call now" and r["rep_owner"] == rep]
        await pg.locator("input[data-call]").nth(1).check()   # tick the 2nd, then the 1st
        await pg.locator("input[data-call]").nth(0).check()
        check(f"queue link opens {rep}'s Call now queue", "Sofia Marquez" in await pg.inner_text("#list h2"))
        check("next call skips ticked accounts", queue[2] in await pg.inner_text(".nextbar"))
        await pg.reload()
        await pg.wait_for_selector(".nextbar")
        check("ticks survive a reload", "2 of" in await pg.inner_text(".nextbar"))

        await browser.close()
    print(f"\n{'All checks passed.' if not fails else f'{fails} check(s) failed.'}")
    sys.exit(1 if fails else 0)

asyncio.run(main())
