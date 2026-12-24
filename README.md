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
| `index.html` | 앱 본체 (오피스 맵 · 회의실 · 작업실 · 현황 · 메모) — **이 파일이 원본** |
| `manifest.webmanifest` | 앱 이름·아이콘·테마(`#ec4899`)·standalone 설정 |
| `icon-192.png` / `icon-512.png` | 홈 화면 아이콘 (핑크 찌호, `ㅈ` 눈 + 리본) |
| `office-map.webp` | 아이소메트릭 오피스 맵 일러스트 |
| `sw.js` | 오프라인 캐시 (network-first). **내용을 고치면 `CACHE` 버전을 올립니다** |
| `tools/` | 아이콘 생성 · 검수 스크립트 |

## 현황 갱신하기

1. `index.html`의 기준일(`2026.12.24`)·지휘실 브리핑·4개 파트 카드·`ROOMS` 보고·현황 탭을 최신 내용으로 고칩니다.
2. `sw.js`의 `CACHE = "jiho-office-vN"` 숫자를 올립니다. (network-first라 온라인이면 최신을 받지만, 껐다 켠 앱이 옛 화면을 물고 있지 않도록 버전을 올려 캐시를 비웁니다.)
3. `python3 tools/local_check.py` → `git push` → Pages 빌드 뒤 `python3 tools/live_check.py`.

**공개 URL입니다.** 거래처·파트너 실명, 내부 금액·미수금, 개인 주소·연락처는 넣지 않고 `대형 리조트`, `신규 수입사`처럼 일반화해 적습니다.

## 검수

```bash
python3 tools/local_check.py   # 로컬 정적 서버로 렌더·시트·매니페스트·콘솔 확인 (스크린샷 tools/preview/)
python3 tools/live_check.py    # 실제 Pages 주소에서 같은 항목 확인
python3 tools/make_icons.py    # 아이콘 재생성
```

원본 시안은 워크스페이스 `downloads/jiho-office/template.html`(맵 이미지 자리는 `{{OFFICE_MAP}}`)이고, 배포판 `index.html`은 여기에 PWA 메타와 서비스워커 등록만 더한 것입니다.
