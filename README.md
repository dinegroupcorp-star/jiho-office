# 🎀 찌호 비서실

다인그룹 최호열 대표를 위한 **찌호 비서실 PWA** — 오피스 맵 위에서 4개 파트 캐릭터가 움직이고, 방을 누르면 찌호가 파트별 보고를 열어 줍니다.

## 접속 주소

**https://dinegroupcorp-star.github.io/jiho-office/**

## 홈 화면에 앱처럼 추가하기

**안드로이드 (Chrome)**
1. 위 주소를 엽니다.
2. 오른쪽 위 ⋮ → **앱 설치** (또는 **홈 화면에 추가**)를 누릅니다.
3. 바탕화면에 핑크 찌호 아이콘이 생기고, 주소창 없이 전체 화면으로 열립니다.

**아이폰 (Safari)**
1. 위 주소를 엽니다.
2. 아래 공유 버튼 → **홈 화면에 추가** → 추가.

한 번 열어 두면 오프라인에서도 마지막 화면이 열립니다(서비스 워커 캐시).

## 구성

| 파일 | 설명 |
| --- | --- |
| `index.html` | 앱 본체 (오피스 맵 · 회의실 · 작업실 · 현황 · 메모) |
| `manifest.webmanifest` | 앱 이름·아이콘·테마(`#ec4899`)·standalone 설정 |
| `icon-192.png` / `icon-512.png` | 홈 화면 아이콘 (핑크 찌호, `ㅈ` 눈 + 리본) |
| `office-map.webp` | 아이소메트릭 오피스 맵 일러스트 |
| `sw.js` | 오프라인 캐시 (network-first) |
| `tools/` | 아이콘 생성 · 빌드 · 검수 스크립트 |

## 다시 빌드하기

```bash
python3 tools/make_icons.py   # 아이콘 재생성
python3 tools/build.py        # ../jiho-office/template.html → index.html
python3 tools/local_check.py  # 로컬 검수
python3 tools/live_check.py   # 실서버 검수
```

원본 소스는 워크스페이스 `downloads/jiho-office/template.html` (맵 이미지 자리는 `{{OFFICE_MAP}}`).
