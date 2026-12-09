#!/usr/bin/env python3
"""찌호 비서실 → PWA 배포판 빌드 (index.html).

template.html 의 {{OFFICE_MAP}} 자리에 office-map.webp 경로를 넣고,
<head> 에 PWA/홈화면 앱 메타를 붙인다.
"""
import pathlib
import re

ROOT = pathlib.Path("/workspace")
SRC = ROOT / "downloads/jiho-office/template.html"
OUT = ROOT / "downloads/jiho-office-deploy/index.html"

HEAD_ADD = """<link rel="manifest" href="./manifest.webmanifest">
<link rel="icon" type="image/png" sizes="192x192" href="./icon-192.png">
<link rel="icon" type="image/png" sizes="512x512" href="./icon-512.png">
<link rel="apple-touch-icon" href="./icon-192.png">
<meta name="theme-color" content="#ec4899">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="찌호 비서실">
<meta name="application-name" content="찌호 비서실">
<meta name="description" content="다인그룹 최호열 대표를 위한 찌호 비서실 — 오피스 맵, 파트별 보고, 오늘의 메모.">
"""

html = SRC.read_text(encoding="utf-8")

# 1) 오피스 맵 이미지: base64 대신 정적 파일(webp)
assert html.count("{{OFFICE_MAP}}") == 1
html = html.replace("{{OFFICE_MAP}}", "./office-map.webp")

# 2) theme-color 는 핑크 하나만 남긴다
html = html.replace('<meta name="theme-color" content="#F7EFE2">\n', "")

# 3) head 닫는 직전에 PWA 메타 삽입
assert html.count("</head>") == 1
html = html.replace("</head>", HEAD_ADD + "</head>")

SW_REG = """<script>
  /* 홈 화면 앱(standalone) + 오프라인 캐시
     새 버전이 설치되면 한 번만 새로고침해 최신 화면을 바로 보여 준다. */
  if ("serviceWorker" in navigator && location.protocol === "https:") {
    var hadController = !!navigator.serviceWorker.controller;
    var reloaded = false;
    navigator.serviceWorker.addEventListener("controllerchange", function(){
      if (!hadController || reloaded) return;
      reloaded = true;
      location.reload();
    });
    window.addEventListener("load", function(){
      navigator.serviceWorker.register("./sw.js", {scope: "./"}).then(function(reg){
        reg.update().catch(function(){});
      }).catch(function(){});
    });
  }
</script>
</body>"""
assert html.count("</body>") == 1
html = html.replace("</body>", SW_REG)

# 4) 남은 placeholder 없는지 확인
left = re.findall(r"\{\{[A-Z_]+\}\}", html)
assert not left, left

OUT.write_text(html, encoding="utf-8")
print("wrote", OUT, len(html), "bytes")
