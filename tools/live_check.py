#!/usr/bin/env python3
"""실서버(https://dinegroupcorp-star.github.io/jiho-office/) 검증 — 콘솔/네트워크/시트."""
import asyncio
import json
import os
import pathlib

from playwright.async_api import async_playwright

ROOT = pathlib.Path("/workspace")
OUT = ROOT / "downloads/jiho-office-deploy/tools/preview"
URL = "https://dinegroupcorp-star.github.io/jiho-office/"
CHROME = "/workspace/.cache/pw/chrome-headless-shell-linux64/chrome-headless-shell"
ENV = dict(os.environ)
ENV["LD_LIBRARY_PATH"] = "/workspace/libpkgs/usr/lib/x86_64-linux-gnu:/workspace/libpkgs/lib/x86_64-linux-gnu"


async def main():
    report = {"url": URL, "checks": [], "console": [], "responses": {}}

    def ok(name, cond, detail=""):
        report["checks"].append({"name": name, "pass": bool(cond), "detail": detail})

    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME, headless=True, env=ENV,
                                          args=["--font-render-hinting=none", "--disable-lcd-text"])
        ctx = await browser.new_context(viewport={"width": 412, "height": 915}, device_scale_factor=2,
                                        is_mobile=True, has_touch=True, locale="ko-KR", timezone_id="Europe/Paris")
        page = await ctx.new_page()
        page.on("console", lambda m: report["console"].append({"type": m.type, "text": m.text[:300]}))
        page.on("pageerror", lambda e: report["console"].append({"type": "pageerror", "text": str(e)[:300]}))
        page.on("response", lambda r: report["responses"].setdefault(
            r.url.split("/")[-1] or "root", {"status": r.status, "type": r.headers.get("content-type", "")}))

        resp = await page.goto(URL, wait_until="load")
        ok("GET index 200", resp and resp.status == 200, f"status={getattr(resp, 'status', None)}")
        await page.wait_for_timeout(2500)

        nw = await page.evaluate("() => { const i=document.querySelector('.map-img'); return i && i.complete ? i.naturalWidth : 0 }")
        ok("map image decoded", nw == 1254, f"naturalWidth={nw}")

        anim = await page.evaluate("() => getComputedStyle(document.querySelector('.actor--jiho .body')).animationName")
        ok("character animation bob", anim == "bob", str(anim))

        actors = await page.evaluate("() => document.querySelectorAll('.actor').length")
        ok("4 actors", actors == 4, str(actors))

        sw = await page.evaluate("""async () => { const r = navigator.serviceWorker ? await navigator.serviceWorker.getRegistration() : null;
          return r ? {scope: r.scope, state: r.active ? r.active.state : 'none'} : null }""")
        ok("service worker active", bool(sw) and sw.get("state") == "activated", json.dumps(sw))

        theme = await page.evaluate("() => document.querySelector('meta[name=theme-color]').content")
        ok("theme-color pink", theme == "#ec4899", theme)

        await page.screenshot(path=str(OUT / "live-office.png"), full_page=False)

        await page.click('.room-tag[data-room="meeting"]')
        await page.wait_for_timeout(600)
        opened = await page.evaluate("() => { const s=document.querySelector('.sheet'); return s ? s.className : null }")
        vis = await page.is_visible(".sheet .sheet-title, .sheet h3")
        ok("room tab opens sheet", "show" in (opened or ""), f"class={opened} titleVisible={vis}")
        body_len = await page.evaluate("() => document.querySelector('#sheetBody').innerText.trim().length")
        ok("sheet has content", body_len > 40, f"innerText {body_len} chars")
        await page.wait_for_timeout(400)
        await page.screenshot(path=str(OUT / "live-sheet.png"), full_page=False)

        # 설치 조건: 매니페스트 파싱 + 아이콘 크기
        mf = await page.evaluate("""async () => {
          const href = document.querySelector('link[rel=manifest]').href;
          const r = await fetch(href, {cache: 'no-store'});
          const j = await r.json();
          return {status: r.status, name: j.name, short_name: j.short_name, display: j.display,
                  start_url: j.start_url, background: j.background_color, theme: j.theme_color,
                  icons: j.icons.map(i => i.sizes + ':' + i.purpose)};
        }""")
        report["manifest_http"] = mf["status"]
        ok("manifest fetched 200", mf["status"] == 200, f"status={mf['status']}")
        ok("manifest installable", mf["status"] == 200 and mf["name"] == "찌호 비서실" and mf["display"] == "standalone"
           and len(mf["icons"]) >= 2, json.dumps(mf, ensure_ascii=False))

        await browser.close()

    bad = [c for c in report["console"] if c["type"] in ("error", "pageerror")]
    warn = [c for c in report["console"] if c["type"] == "warning"]
    ok("console errors 0", len(bad) == 0, json.dumps(bad, ensure_ascii=False)[:600])
    report["warnings"] = warn
    passed = sum(1 for c in report["checks"] if c["pass"])
    report["summary"] = f"{passed}/{len(report['checks'])} passed"
    print(json.dumps(report, ensure_ascii=False, indent=1))
    (OUT / "live-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
