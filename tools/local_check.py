#!/usr/bin/env python3
"""배포판 로컬 검수: 이 저장소를 정적 서버로 열어 맵/시트/매니페스트/아이콘/콘솔을 확인한다.

사용법: python3 tools/local_check.py
"""
import asyncio
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.request

from playwright.async_api import async_playwright

BASE_DIR = pathlib.Path(__file__).resolve().parents[1]
OUT = BASE_DIR / "tools" / "preview"
PORT = 8899
BASE = f"http://127.0.0.1:{PORT}/"
CHROME = os.environ.get("PW_CHROME") or None
ENV = dict(os.environ)
if pathlib.Path("/workspace/libpkgs/usr/lib/x86_64-linux-gnu").exists():
    ENV["LD_LIBRARY_PATH"] = "/workspace/libpkgs/usr/lib/x86_64-linux-gnu:/workspace/libpkgs/lib/x86_64-linux-gnu"


def http_status(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            return r.status, len(r.read())
    except Exception as e:  # noqa: BLE001
        return str(e), 0


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    srv = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
        cwd=str(BASE_DIR), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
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

        sw_src = (BASE_DIR / "sw.js").read_text(encoding="utf-8")
        ok("sw cache bumped (>v1)", bool(re.search(r"jiho-office-v(\d+)", sw_src)) and int(re.search(r"jiho-office-v(\d+)", sw_src).group(1)) > 1, sw_src.splitlines()[1] if len(sw_src.splitlines()) > 1 else "")

        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=CHROME, headless=True, env=ENV,
                                              args=["--font-render-hinting=none", "--disable-lcd-text"])
            ctx = await browser.new_context(viewport={"width": 412, "height": 915}, device_scale_factor=2,
                                            is_mobile=True, has_touch=True, locale="ko-KR", timezone_id="Asia/Seoul")
            page = await ctx.new_page()
            page.on("console", lambda m: report["console"].append({"type": m.type, "text": m.text[:300]}))
            page.on("pageerror", lambda e: report["console"].append({"type": "pageerror", "text": str(e)[:300]}))

            await page.goto(BASE, wait_until="load")
            await page.wait_for_timeout(1400)

            nw = await page.evaluate("() => { const i=document.querySelector('.map-img'); return i && i.complete ? i.naturalWidth : 0 }")
            ok("map webp decoded", nw > 0, f"naturalWidth={nw}")

            sw = await page.evaluate("() => [document.documentElement.scrollWidth, window.innerWidth]")
            ok("no horizontal overflow", sw[0] <= sw[1], f"{sw}")

            actors = await page.evaluate("() => document.querySelectorAll('.actor').length")
            ok("4 actors", actors == 4, str(actors))

            anim = await page.evaluate("() => getComputedStyle(document.querySelector('.actor--jiho .body')).animationName")
            ok("character animation", anim and anim != "none", str(anim))

            body = await page.evaluate("() => document.body.innerText")
            ok("기준일 2027.01.01", "2027.01.01" in body, "")
            ok("오피스 맵 핵심 반영", "마감 브리핑" in body and "50편" in body, "")
            ok("지휘실 한 줄 보고", "마감 브리핑" in body, "")
            for leak in ["미라클브루어리", "천안", "폴햄", "유니클로", "당근", "이스트폴", "동두천브루어리", "김민한", "최지인", "마켓뱅", "루비스에도", "971,729", "2,244,220", "1,757,580", "3.7억", "3.697억", "213억", "5명 미만", "주도락", "굿앤굿스", "한남", "루비스", "술내비", "다온세무", "베스트빌", "54허6962", "42호7094", "1,932", "1,757,580", "1,464,540", "엔카", "소노", "남이섬", "페어몬트", "메인텔레콤", "젠니혼", "세인에프앤비", "윤강", "성주현", "강푸징", "풀만", "FJ코리아", "한가람", "굿앤굿스", "지호", "지영", "정지영", "이현석", "커몬드링크", "임곡로", "청송", "퍼스트게이트", "스타트업데일리", "김태호", "서도훈", "한예은", "한경TV", "대신유통", "플래티넘", "아트몬스터", "금군양조", "찰스", "카카오엔터", "푸디", "푸디팩", "서주방", "이마트", "석이원주조", "다농바이오", "장윤정", "SH푸드랩", "에스에이치푸드랩", "장영환", "한기선", "이준우", "별맥브루잉", "캐년", "494,800", "571,200", "1,066,000", "628,320", "620,840", "accntNm", "@accor", "@hanmail", "부족한녀석들", "바로고", "정책소통K", "Happy olé", "happy olé", "샤인", "소요에프앤비", "트러스테이", "권석헌", "이승오", "유웨이어플라이", "나파와인", "나파", "박정", "박서영", "이경근", "리랑", "엔드플랜", "월계관", "조보현", "그린빌", "해랑달", "최재연", "최지호", "김선회", "전승준", "여철기", "굿드링크", "스타로지스", "아이퀘스트", "쏠비치", "주도락", "에스엘", "drc7710", "371,827", "562,980", "버팔로", "theo@", "가평", "칼봉산", "DB손해보험", "PayPal", "50661515", "50670451", "50670672", "50670725", "50670771", "50670802", "9SPvJaFkeYuM8v6E", "모찌", "타이거카츠", "델씨엘로", "산해성찬", "장모님", "변산", "김가희", "양양", "2,674,320", "243,120", "2,431,200", "이지컷", "easycut", "졸업식", "서동환", "황지혜", "큐비틱", "이서준", "xian72", "E844459846", "likeklim", "비나다", "손동환", "__end__"]:
                ok(f"비공개 이름 없음: {leak}", leak not in body, "")

            src = (BASE_DIR / "index.html").read_text(encoding="utf-8")
            for leak in ["미라클브루어리", "천안", "폴햄", "유니클로", "당근", "이스트폴", "동두천브루어리", "김민한", "최지인", "마켓뱅", "루비스에도", "971,729", "2,244,220", "1,757,580", "3.7억", "3.697억", "213억", "5명 미만", "한경TV", "성주현", "대신유통", "플래티넘", "아트몬스터", "금군양조", "더 바텐더",
                         "주도락", "굿앤굿스", "한남", "루비스", "술내비", "다온세무", "베스트빌", "54허6962", "42호7094", "1,932", "1,757,580", "1,464,540", "엔카", "소노", "남이섬", "풀만", "페어몬트", "세인에프앤비", "메인텔레콤", "커몬드링크",
                         "퍼스트게이트", "지호", "지영", "정지영", "이현석", "강푸징", "임곡로", "청송", "김태호",
                         "서도훈", "한예은", "찰스", "한가람", "카카오엔터", "푸디", "푸디팩", "서주방", "이마트", "석이원주조", "다농바이오", "장윤정", "SH푸드랩", "에스에이치푸드랩", "장영환", "한기선", "이준우", "별맥브루잉", "캐년", "494,800", "571,200", "1,066,000", "628,320", "620,840", "accntNm", "@accor", "@hanmail", "부족한녀석들", "바로고", "정책소통K", "Happy olé", "happy olé", "샤인", "소요에프앤비", "트러스테이", "권석헌", "이승오", "유웨이어플라이", "나파와인", "나파", "박정", "박서영", "이경근", "리랑", "엔드플랜", "월계관", "조보현", "그린빌", "해랑달", "최재연", "최지호", "김선회", "전승준", "여철기", "굿드링크", "스타로지스", "아이퀘스트", "쏠비치", "주도락", "에스엘", "drc7710", "371,827", "562,980", "버팔로", "theo@", "가평", "칼봉산", "DB손해보험", "PayPal", "50661515", "50670451", "50670672", "50670725", "50670771", "50670802", "9SPvJaFkeYuM8v6E", "모찌", "타이거카츠", "델씨엘로", "산해성찬", "장모님", "변산", "김가희", "양양", "2,674,320", "243,120", "2,431,200", "이지컷", "easycut", "졸업식", "서동환", "황지혜", "큐비틱", "이서준", "xian72", "E844459846", "likeklim", "비나다", "손동환", "__end__"]:
                ok(f"소스에도 비공개 이름 없음: {leak}", leak not in src, "")

            clock = await page.evaluate("() => document.querySelector('#nowTime').textContent")
            ok("KST 시계 표시", bool(clock and ":" in clock), clock)

            await page.screenshot(path=str(OUT / "local-office.png"), full_page=False)

            # 방 탭 → 시트 열기
            await page.click('.room-tag[data-room="work"]')
            await page.wait_for_timeout(500)
            sheet_open = await page.evaluate("() => document.body.classList.contains('locked') && !!document.querySelector('.sheet.show, .sheet.open, .sheet[aria-hidden=\"false\"]')")
            report["sheet_probe"] = await page.evaluate("() => { const s=document.querySelector('#sheet, .sheet'); return s ? s.className : null }")
            ok("room tab opens sheet", sheet_open, json.dumps(report["sheet_probe"]))
            sheet_txt = await page.evaluate("() => document.querySelector('#sheetBody').innerText")
            ok("sheet has 50편·v3.8.31 내용", "50편" in sheet_txt and "v3.8.31" in sheet_txt, sheet_txt[:80].replace("\n", " "))
            await page.screenshot(path=str(OUT / "local-sheet.png"))

            # 탭 전환
            for view, label in [("meeting", "대회의실"), ("work", "작업실"), ("status", "현황")]:
                await page.evaluate("() => document.querySelector('#sheetClose').click()")
                await page.wait_for_timeout(200)
                await page.click(f'.tab[data-view="{view}"]')
                await page.wait_for_timeout(300)
                vis = await page.evaluate(f"() => getComputedStyle(document.querySelector('#view-{view}')).display")
                txt = await page.evaluate(f"() => document.querySelector('#view-{view}').innerText.length")
                ok(f"탭 {label} 열림", vis != "none" and txt > 100, f"display={vis} chars={txt}")
                await page.screenshot(path=str(OUT / f"local-{view}.png"))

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
    (OUT / "local-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
