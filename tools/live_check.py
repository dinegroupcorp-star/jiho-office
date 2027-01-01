#!/usr/bin/env python3
"""실서버(https://dinegroupcorp-star.github.io/jiho-office/) 검증 — 콘솔/네트워크/시트/최신 날짜.

사용법: python3 tools/live_check.py
"""
import asyncio
import json
import os
import pathlib

from playwright.async_api import async_playwright

BASE_DIR = pathlib.Path(__file__).resolve().parents[1]
OUT = BASE_DIR / "tools" / "preview"
URL = "https://dinegroupcorp-star.github.io/jiho-office/"
CHROME = os.environ.get("PW_CHROME") or None
ENV = dict(os.environ)
if pathlib.Path("/workspace/libpkgs/usr/lib/x86_64-linux-gnu").exists():
    ENV["LD_LIBRARY_PATH"] = "/workspace/libpkgs/usr/lib/x86_64-linux-gnu:/workspace/libpkgs/lib/x86_64-linux-gnu"


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report = {"url": URL, "checks": [], "console": [], "responses": {}}

    def ok(name, cond, detail=""):
        report["checks"].append({"name": name, "pass": bool(cond), "detail": detail})

    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME, headless=True, env=ENV,
                                          args=["--font-render-hinting=none", "--disable-lcd-text"])
        ctx = await browser.new_context(viewport={"width": 412, "height": 915}, device_scale_factor=2,
                                        is_mobile=True, has_touch=True, locale="ko-KR", timezone_id="Asia/Seoul")
        page = await ctx.new_page()
        page.on("console", lambda m: report["console"].append({"type": m.type, "text": m.text[:300]}))
        page.on("pageerror", lambda e: report["console"].append({"type": "pageerror", "text": str(e)[:300]}))
        page.on("response", lambda r: report["responses"].setdefault(
            r.url.split("/")[-1] or "root", {"status": r.status, "type": r.headers.get("content-type", "")}))

        resp = await page.goto(URL, wait_until="load")
        ok("GET index 200", resp and resp.status == 200, f"status={getattr(resp, 'status', None)}")
        await page.wait_for_timeout(2500)

        nw = await page.evaluate("() => { const i=document.querySelector('.map-img'); return i && i.complete ? i.naturalWidth : 0 }")
        ok("map image decoded", nw > 0, f"naturalWidth={nw}")

        anim = await page.evaluate("() => getComputedStyle(document.querySelector('.actor--jiho .body')).animationName")
        ok("character animation bob", anim and anim != "none", str(anim))

        actors = await page.evaluate("() => document.querySelectorAll('.actor').length")
        ok("4 actors", actors == 4, str(actors))

        sw = await page.evaluate("""async () => { const r = navigator.serviceWorker ? await navigator.serviceWorker.getRegistration() : null;
          return r ? {scope: r.scope, state: r.active ? r.active.state : 'none'} : null }""")
        ok("service worker active", bool(sw) and sw.get("state") == "activated", json.dumps(sw))

        theme = await page.evaluate("() => document.querySelector('meta[name=theme-color]').content")
        ok("theme-color pink", theme == "#ec4899", theme)

        body = await page.evaluate("() => document.body.innerText")
        ok("실서버에 2027.01.01 반영", "2027.01.01" in body, "")
        ok("지휘실 한 줄 보고", "마감 브리핑" in body, "")
        for leak in ["미라클브루어리", "천안", "폴햄", "유니클로", "당근", "이스트폴", "동두천브루어리", "김민한", "최지인", "마켓뱅", "루비스에도", "971,729", "2,244,220", "1,757,580", "3.7억", "3.697억", "213억", "5명 미만", "주도락", "굿앤굿스", "한남", "루비스", "술내비", "다온세무", "베스트빌", "54허6962", "42호7094", "1,932", "1,757,580", "1,464,540", "엔카", "소노", "남이섬", "페어몬트", "메인텔레콤", "젠니혼", "세인에프앤비", "윤강", "풀만", "FJ코리아", "한가람", "굿앤굿스", "청송", "퍼스트게이트", "스타트업데일리", "김태호", "서도훈", "한예은", "한경TV", "성주현", "대신유통", "플래티넘", "아트몬스터", "금군양조", "찰스", "카카오엔터", "푸디", "푸디팩", "서주방", "이마트", "석이원주조", "다농바이오", "장윤정", "SH푸드랩", "에스에이치푸드랩", "장영환", "한기선", "이준우", "별맥브루잉", "캐년", "494,800", "571,200", "1,066,000", "628,320", "620,840", "accntNm", "@accor", "@hanmail", "부족한녀석들", "바로고", "정책소통K", "Happy olé", "happy olé", "샤인", "소요에프앤비", "트러스테이", "권석헌", "이승오", "유웨이어플라이", "나파와인", "나파", "박정", "박서영", "이경근", "리랑", "엔드플랜", "월계관", "조보현", "지호", "지영", "정지영", "주도락", "그린빌", "에스엘", "drc7710", "371,827", "562,980", "버팔로", "theo@", "해랑달", "최재연", "최지호", "김선회", "전승준", "여철기", "굿드링크", "스타로지스", "아이퀘스트", "쏠비치", "변산", "김가희", "양양", "2,674,320", "243,120", "2,431,200", "이지컷", "easycut", "졸업식", "서동환", "황지혜", "큐비틱", "이서준", "xian72", "E844459846", "likeklim", "비나다", "손동환"]:
            ok(f"비공개 이름 없음: {leak}", leak not in body, "")

        src = (await (await page.request.get(URL)).text())
        for leak in ["미라클브루어리", "천안", "폴햄", "유니클로", "당근", "이스트폴", "동두천브루어리", "김민한", "최지인", "마켓뱅", "루비스에도", "971,729", "2,244,220", "1,757,580", "3.7억", "3.697억", "213억", "5명 미만", "한경TV", "성주현", "대신유통", "플래티넘", "아트몬스터", "금군양조", "더 바텐더",
                     "주도락", "굿앤굿스", "한남", "루비스", "술내비", "다온세무", "베스트빌", "54허6962", "42호7094", "1,932", "1,757,580", "1,464,540", "엔카", "소노", "남이섬", "풀만", "페어몬트", "세인에프앤비", "메인텔레콤", "커몬드링크",
                     "퍼스트게이트", "지호", "지영", "정지영", "이현석", "강푸징", "임곡로", "청송", "김태호",
                     "서도훈", "한예은", "찰스", "한가람", "카카오엔터", "푸디", "푸디팩", "서주방", "이마트", "석이원주조", "다농바이오", "장윤정", "SH푸드랩", "에스에이치푸드랩", "장영환", "한기선", "이준우", "별맥브루잉", "캐년", "494,800", "571,200", "1,066,000", "628,320", "620,840", "accntNm", "@accor", "@hanmail", "부족한녀석들", "바로고", "정책소통K", "Happy olé", "happy olé", "샤인", "소요에프앤비", "트러스테이", "권석헌", "이승오", "유웨이어플라이", "나파와인", "나파", "박정", "박서영", "이경근", "리랑", "엔드플랜", "월계관", "조보현", "그린빌", "해랑달", "최재연", "최지호", "김선회", "전승준", "여철기", "굿드링크", "스타로지스", "아이퀘스트", "쏠비치", "주도락", "에스엘", "drc7710", "371,827", "562,980", "버팔로", "theo@", "가평", "칼봉산", "DB손해보험", "PayPal", "50661515", "50670451", "50670672", "50670725", "50670771", "50670802", "9SPvJaFkeYuM8v6E", "모찌", "타이거카츠", "델씨엘로", "산해성찬", "장모님", "변산", "김가희", "양양", "2,674,320", "243,120", "2,431,200", "이지컷", "easycut", "졸업식", "서동환", "황지혜", "큐비틱", "이서준", "xian72", "E844459846", "likeklim", "비나다", "손동환", "__end__"]:
            ok(f"소스에도 비공개 이름 없음: {leak}", leak not in src, "")

        await page.screenshot(path=str(OUT / "live-office.png"), full_page=False)

        await page.click('.room-tag[data-room="meeting"]')
        await page.wait_for_timeout(600)
        opened = await page.evaluate("() => { const s=document.querySelector('.sheet'); return s ? s.className : null }")
        ok("room tab opens sheet", "show" in (opened or ""), f"class={opened}")
        body_len = await page.evaluate("() => document.querySelector('#sheetBody').innerText.trim().length")
        ok("sheet has content", body_len > 40, f"innerText {body_len} chars")
        await page.wait_for_timeout(400)
        await page.screenshot(path=str(OUT / "live-sheet.png"), full_page=False)

        # 설치 조건: 매니페스트 파싱 + 아이콘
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

        # 서비스워커 캐시 이름 확인
        cache = await page.evaluate("""async () => { const r = await navigator.serviceWorker.getRegistration();
          const w = r && (r.active || r.installing || r.waiting); if (!w) return null;
          const names = await caches.keys(); return names }""")
        report["caches"] = cache
        ok("cache version bumped (v1 아님)", bool(cache) and all("jiho-office-v1" != n for n in cache), json.dumps(cache))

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
