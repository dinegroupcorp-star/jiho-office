#!/usr/bin/env python3
"""배포판 로컬 검수: 정적 서버로 열어 맵/시트/매니페스트/아이콘/콘솔 확인."""
import asyncio
import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.request

from playwright.async_api import async_playwright

ROOT = pathlib.Path("/workspace")
DEPLOY = ROOT / "downloads/jiho-office-deploy"
PORT = 8899
BASE = f"http://127.0.0.1:{PORT}/"
CHROME = "/workspace/.cache/pw/chrome-headless-shell-linux64/chrome-headless-shell"
ENV = dict(os.environ)
ENV["LD_LIBRARY_PATH"] = "/workspace/libpkgs/usr/lib/x86_64-linux-gnu:/workspace/libpkgs/lib/x86_64-linux-gnu"


def http_status(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            return r.status, len(r.read())
    except Exception as e:  # noqa: BLE001
        return str(e), 0


async def main():
    srv = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
        cwd=str(DEPLOY), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    time.sleep(1.2)
    report = {"checks": [], "console": [], "http": {}}

    def ok(name, cond, detail=""):
        report["checks"].append({"name": name, "pass": bool(cond), "detail": detail})

    try:
        for f in ["index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "office-map.webp", "sw.js"]:
            st, size = http_status(BASE + f)
            report["http"][f] = {"status": st, "bytes": size}
            ok(f"GET {f} 200", st == 200, f"status={st} bytes={size}")

        man = json.loads(urllib.request.urlopen(BASE + "manifest.webmanifest", timeout=10).read())
        ok("manifest fields", all(k in man for k in ["name", "short_name", "start_url", "display", "background_color", "theme_color", "icons"]), json.dumps({k: man.get(k) for k in ["name", "short_name", "start_url", "display", "background_color", "theme_color"]}, ensure_ascii=False))
        ok("manifest icons 2종+", len(man.get("icons", [])) >= 2, str([i["sizes"] for i in man.get("icons", [])]))

        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=CHROME, headless=True, env=ENV,
                                              args=["--font-render-hinting=none", "--disable-lcd-text"])
            ctx = await browser.new_context(viewport={"width": 412, "height": 915}, device_scale_factor=2,
                                            is_mobile=True, has_touch=True, locale="ko-KR", timezone_id="Europe/Paris")
            page = await ctx.new_page()
            page.on("console", lambda m: report["console"].append({"type": m.type, "text": m.text[:300]}))
            page.on("pageerror", lambda e: report["console"].append({"type": "pageerror", "text": str(e)[:300]}))

            await page.goto(BASE, wait_until="load")
            await page.wait_for_timeout(1200)

            nw = await page.evaluate("() => { const i=document.querySelector('.map-img'); return i && i.complete ? i.naturalWidth : 0 }")
            ok("map webp decoded", nw > 0, f"naturalWidth={nw}")

            sw = await page.evaluate("() => [document.documentElement.scrollWidth, window.innerWidth]")
            ok("no horizontal overflow", sw[0] <= sw[1], f"{sw}")

            actors = await page.evaluate("() => document.querySelectorAll('.actor').length")
            ok("4 actors", actors == 4, str(actors))

            anim = await page.evaluate("() => getComputedStyle(document.querySelector('.actor--jiho .body')).animationName")
            ok("character animation", anim and anim != "none", str(anim))

            # 방 탭 → 시트 열기
            await page.click('.room-tag[data-room="work"]')
            await page.wait_for_timeout(500)
            sheet_open = await page.evaluate("() => document.body.classList.contains('locked') && !!document.querySelector('.sheet.show, .sheet.open, .sheet[aria-hidden=\"false\"]')")
            report["sheet_probe"] = await page.evaluate("() => { const s=document.querySelector('#sheet, .sheet'); return s ? s.className : null }")
            ok("room tab opens sheet", sheet_open, json.dumps(report["sheet_probe"]))
            await page.screenshot(path=str(DEPLOY / "tools/preview/local-sheet.png"))

            # 매니페스트 링크/아이콘 해석
            hrefs = await page.evaluate("""() => ({
              manifest: document.querySelector('link[rel=manifest]')?.href,
              icon: document.querySelector('link[rel=icon]')?.href,
              apple: document.querySelector('link[rel=apple-touch-icon]')?.href,
              theme: document.querySelector('meta[name=theme-color]')?.content
            })""")
            ok("head pwa links", hrefs["manifest"].endswith("manifest.webmanifest") and hrefs["apple"].endswith("icon-192.png") and hrefs["theme"] == "#ec4899", json.dumps(hrefs, ensure_ascii=False))

            await browser.close()
    finally:
        srv.terminate()

    errors = [c for c in report["console"] if c["type"] in ("error", "pageerror")]
    ok("console errors 0", len(errors) == 0, json.dumps(errors, ensure_ascii=False)[:500])
    passed = sum(1 for c in report["checks"] if c["pass"])
    report["summary"] = f"{passed}/{len(report['checks'])} passed"
    print(json.dumps(report, ensure_ascii=False, indent=1))
    (DEPLOY / "tools/preview/local-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
