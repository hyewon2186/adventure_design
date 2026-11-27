# 07 API 명세서 — 생활쓰레기 분류 AI 도우미

> **최종 구현과의 관계 (2026-11-24)** — 이 문서는 기획·설계 단계에 쓴 문서입니다. 그 뒤 대상이 **순천시민 전체**로 넓어졌고, 앱은 서버 없이 기기 안에서 동작하도록 구현했으며, AI는 직접 학습한 **MobileNetV2(시험 정확도 92.4%)**를 씁니다. 본문의 기숙사·건물·서버·랭킹 관련 내용은 설계 당시 기록이고, 요구사항별 최종 구현 상태와 측정 결과는 [`docs/00_최종_구현_대조표.md`](../00_최종_구현_대조표.md)에 있습니다.


| 항목 | 내용 |
|------|------|
| 문서 유형 | API 명세서 (표준 문서 13종 중 07번) |
| 버전 | v1.7 |
| 작성일 | 2026-09-21 (최종 수정 2026-10-07) |
| 작성방식 | 신규 |
| 근거 문서 | **(v1.7) 03 기능명세서 v1.6·06 데이터모델 v1.8** (FR-10·D-11·T-15 폐기 2026-10-09) · **(v1.5) 03 기능명세서 v1.4** (NFR-31 한국 시간) · **팀 결정 2026-10-07** (FR-04 이유 복습 카드 SCR-08 ⑤ / 주간 경계 월 00:00 ~ 일 24:00) · **06 데이터모델 v1.6** (§3.7 주 경계, 가정 A-D16·A-D17), `docs/design/06_데이터모델_ERD.md` (표 T-01~T-15, 공통코드 §3, 가정 A-D1~A-D17 — v1.4 레벨·뱃지 개편, v1.5 기숙사 5곳·`note` 칸 반영), `docs/design/03_기능명세서.md` (FR-01~FR-09, 4장 API 개략 API-01~API-10, NFR-07·09·19·23, v1.2의 3.8절 레벨표·FR-06·FR-07·NFR-29·NFR-30), `docs/design/02_기획서.md` (5.4 온디바이스 원칙, 7.2 개인정보 제약), `docs/design/_문서정의_13종.md` |
| 이어지는 문서 | `09_보안_개인정보.md` (인증 방식 최종 확정), `10_테스트_QA.md` (에러 시나리오 시험) |

> 이 문서는 **"화면(앱)과 서버가 어떤 창구로, 무엇을 주고받는가"** 를 한 글자 단위까지 정하는 문서입니다.
> 03 기능명세서 4장의 개략 목록(API-01~API-10)을 실제 주소·요청·응답·에러코드·호출 예시까지 확정합니다.
> 항목 이름·자료형은 **06 데이터모델에서 정한 표 구조를 그대로** 따릅니다. 06이 먼저이고 07이 그 다음인 이유입니다.

**이 문서에서 처음 나오는 약어·용어**

| 용어 | 뜻 (쉬운 말로) |
|------|--------------|
| **API** (Application Programming Interface) | 화면과 서버가 정보를 주고받는 **약속된 창구**. 창구 번호와 서류 양식을 미리 정해 두는 것과 같습니다 |
| **엔드포인트(endpoint)** | 창구 하나하나의 주소. 예: `/v1/records` |
| **REST** | 오늘날 웹에서 가장 널리 쓰는 API 방식. "주소(무엇을)" + "동작(어떻게)"으로 나눠 표현합니다 |
| **GET / POST / PATCH / DELETE** | 동작의 종류. **GET**=가져오기(조회) · **POST**=새로 만들기 · **PATCH**=일부 고치기 · **DELETE**=지우기 |
| **요청(Request) / 응답(Response)** | 앱이 서버에 보내는 것 / 서버가 돌려주는 것 |
| **헤더(header)** | 요청·응답에 딸려 가는 부가 정보 칸. 본문과 달리 "누가 보냈는지" 같은 메타 정보를 담습니다 |
| **본문(body)** | 실제 주고받는 내용물. 이 문서에서는 전부 JSON 형식 |
| **JSON** (JavaScript Object Notation) | `{"이름": "값"}` 형태로 정보를 적는 표준 글자 형식. 사람도 읽을 수 있습니다 |
| **쿼리 파라미터(query parameter)** | 주소 뒤에 `?buildingCode=DORM-A`(진리관) 처럼 붙이는 조회 조건 |
| **경로 변수(path variable)** | 주소 중간에 들어가는 값. 예: `/records/{recordId}`의 `{recordId}` |
| **HTTP 상태코드** | 서버가 결과를 숫자로 알려주는 표준 값. 200=성공, 404=없음, 500=서버 오류 등 |
| **HTTPS** | 통신 내용을 암호화하는 보안 규격. 중간에서 훔쳐보지 못하게 합니다 (NFR-23) |
| **멱등(idempotent)** | 같은 요청을 두 번 보내도 결과가 한 번 보낸 것과 같은 성질. 버튼 연타로 레벨 횟수가 두 번 오르거나 같은 뱃지가 두 번 지급되는 사고를 막습니다 |
| **ETag / If-None-Match** | "내가 가진 게 최신인가?"를 가볍게 물어보는 표준 방법. 안 바뀌었으면 내용을 안 내려보내 데이터를 아낍니다 |
| **페이지네이션(pagination)** | 많은 목록을 한 번에 다 주지 않고 20건씩 나눠 주는 방식 |
| **레벨 / 뱃지** | (v1.3) 사용자에게 보여주는 성취 표시. **레벨** = 올바르게 배출한 횟수가 쌓이면 오르는 단계(Lv.1 새싹 ~ Lv.5 지구 지킴이), **뱃지** = 정해진 조건을 처음 채우면 받는 기념 표시(5종). 포인트(점수)는 서버 안에서만 계산합니다 (03 기능명세서 3.8절) |
| **유효 배출 세션** | 하루 적립 상한(20세션) 안에 들어온 [배출 완료] 1건. 레벨·뱃지 횟수는 이것만 셉니다 |
| **바텀시트(bottom sheet)** | 화면 아래에서 올라오는 알림 창. 레벨업·새 뱃지를 알릴 때 씁니다 |

---

## 0. 이 API 설계의 대전제 (반드시 먼저 읽을 것)

### 0.1 ★ 사진을 올리는 창구는 없습니다 — 의도된 설계

이 문서 전체를 통틀어 **이미지를 서버로 보내는 엔드포인트가 하나도 없습니다.** 빠뜨린 것이 아닙니다.

| 근거 | 내용 |
|---|---|
| 02 기획서 5.4 | **온디바이스 추론** — AI 판정은 사용자 스마트폰 안에서 이루어지고, 사진은 기기 밖으로 나가지 않는다 |
| 02 기획서 7.2 | 촬영 사진에 사람·방 내부가 담길 수 있음 → 서버 전송 금지가 기본 원칙 |
| 03 기능명세서 NFR-19 | 촬영 사진을 서버로 보내는 통신이 **0건** (10 QA에서 네트워크 기록으로 검사) |
| 06 데이터모델 §5.2 | 15개 표(06 v1.6) 어디에도 이미지 관련 칸이 0개 |

> 따라서 **FR-01(촬영)·FR-02(분류)·FR-04(주의 판정)·FR-05(신뢰도)는 서버 창구를 쓰지 않습니다.**
> 서버 API의 역할은 딱 세 가지입니다 — ① **기록 저장·조회** ② **레벨·뱃지 진행과 랭킹**(포인트는 서버 내부 계산용, NFR-29) ③ **기준 데이터(안내 문구·주의 품목·건물 규정·(v1.5) 수거 규칙·모델 정보) 제공**.

```
[ 스마트폰 안에서 끝나는 일 ]            [ 서버가 하는 일 ]
 사진 촬영 (FR-01)                       배출 기록 저장·조회 (FR-09)
 AI 판정 (FR-02)          ── 판정 결과만 ──▶  레벨 진행·내부 적립 (FR-06)
 "주의" 판정 (FR-04)         (코드·숫자)      뱃지·주간 랭킹 (FR-07)
 신뢰도 분기 (FR-05)      ◀── 기준 데이터 ──   안내 문구·주의 품목·건물 규정 제공 (FR-03·04·08)
 안내 문구 조립 (FR-03)                      모델 배포 정보 제공 (FR-02)
 이유 복습 카드 (FR-04)                       (판정 결과는 서버가 계산·저장하지 않음)
      ↑
   사진은 여기서 끝. 절대 오른쪽으로 넘어가지 않음.
```

### 0.2 인증에 관한 가정 (06 문서 가정 A-D1을 그대로 이어받음)

| 항목 | 내용 |
|---|---|
| **가정 A-A1** | 회원가입·로그인을 만들지 않고, **익명 기기 식별자(UUID)** 를 요청 헤더에 담아 사용자를 구분한다 |
| 왜 | 03 기능명세서 §1.3의 공백(사용자 식별 수단 없음)에 대한 권고안이며, NFR-21(이름·학번·전화번호·이메일 미수집)과 충돌하지 않음 |
| 한계 | 기기를 바꾸거나 브라우저 저장소를 지우면 기록·레벨·뱃지가 이어지지 않음. 비밀번호가 없으므로 **식별자를 알아내면 남의 기록을 볼 수 있음** → §3.4 완화책 |
| **확정 주체** | **09 보안·개인정보 설계서.** 본 문서는 가정 위에서 설계했으며, 확정 결과가 다르면 v1.1로 고침 |

### 0.3 그 밖의 API 설계 가정

| 번호 | 가정 | 왜 |
|:---:|---|---|
| A-A2 | 주소 앞에 **버전 `/v1`** 을 붙인다 | 나중에 규격이 바뀌어도 옛 앱이 계속 동작하도록 |
| A-A3 | 모든 통신은 **HTTPS**, 본문은 **JSON(UTF-8)** | NFR-23 |
| A-A4 | 항목 이름은 **소문자 낙타표기(camelCase)** — 예: `categoryCode` | 06 데이터모델의 DB 칸 이름(`category_code`, 밑줄 표기)과 1:1 대응. DB는 밑줄, API는 낙타표기가 각 분야의 관례 |
| A-A5 | 시각은 모두 **ISO 8601 UTC 문자열** — 예: `2026-09-21T11:02:10Z` | 06 가정 A-D5 |
| A-A6 | 에러 응답 형식은 **모든 창구가 동일** (§4.1) | 화면이 오류 처리 코드를 한 벌만 만들면 됨 |
| A-A7 | 기준 데이터(안내·주의·규정·분류) 조회는 **ETag 캐시**를 지원한다 | NFR-08·NFR-09 — 안 바뀌었으면 안 받아서 데이터·시간 절약 |
| A-A8 | 서버 기본 주소(Base URL)는 `https://api.{배포도메인}/v1` 이며 실제 도메인은 **11 운영·배포 계획서**에서 확정 | 무료 호스팅 선택이 아직 안 됨 (02 기획서 7.2) |

### 0.4 (v1.3) 레벨·뱃지 개편에 따른 응답 원칙

| 번호 | 원칙 | 근거 |
|:---:|---|---|
| A-A9 | 사용자에게 가는 응답의 **주된 성취 값은 레벨·뱃지**입니다. 포인트(점수) 숫자는 서버 내부 계산용이라 응답에 담지 않습니다 (내부 포인트는 06 `point_ledger`·`app_user.total_points`에 그대로 저장) | 03 NFR-29, 02 기획서 N-6 |
| A-A10 | 레벨 정보는 모든 창구에서 **같은 모양의 `levelProgress` 객체**(§2 공통 객체)로 내려줍니다 | 화면이 레벨 표시 코드를 한 벌만 만들면 됨 (A-A6과 같은 취지) |
| A-A11 | 레벨업·새 뱃지는 **EP-12 응답에만** "이번에 생긴 일"로 담고, 같은 세션을 다시 보내면 **처음과 같은 내용**을 돌려줍니다(지급은 1번). 앱은 `clientSessionId`별로 "알림을 이미 보여줬는지"를 기억해 바텀시트를 **한 번만** 띄웁니다 | 03 NFR-30, FR-06 예외(연타·재전송) |
| A-A12 | 새 창구는 추가하지 않습니다 (EP-19 이후 없음). 레벨은 EP-01·02·03·12, 뱃지 카탈로그는 EP-17, 기록별 성취는 EP-13·14로 충분합니다. (v1.5에서 EP-09·EP-10에 더했던 FR-10 `collectionSchedule`은 2026-10-09 폐기) | §1.3 |

### 0.5 (v1.5) 이유 복습 카드·주 경계에 따른 응답 원칙 (수거 요일 원칙 A-A13~A-A15는 2026-10-09 폐기)

| 번호 | 원칙 | 근거 |
|:---:|---|---|
| ~~A-A13~~ | **폐기 (2026-10-09)** — `collectionSchedule`(FR-10 수거 요일) 전용 원칙. 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음 | — |
| ~~A-A14~~ | **폐기 (2026-10-09)** — `collectionSchedule`(FR-10 수거 요일) 전용 원칙. 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음 | — |
| ~~A-A15~~ | **폐기 (2026-10-09)** — `collectionSchedule`(FR-10 수거 요일) 전용 원칙. 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음 | — |
| A-A16 | **이유 복습 카드(FR-04, SCR-08 ⑤)용 새 항목은 없습니다.** 앱은 EP-08(또는 EP-10 `cautions`)의 `reasonText`를 그대로 보여주고, EP-12 요청·응답에 카드 관련 항목을 더하지 않습니다(점수·레벨·뱃지와 무관) | 06 가정 A-D16, 팀 결정(퀴즈 폐기·버튼 없음·점수 무관) |
| A-A17 | 주간 창구(EP-16)의 한 주 = **한국 시간 월 00:00 ~ 일 24:00**, 월요일 자정에 새 주. 새벽 0~3시 배출도 그 달력 날짜의 주에 셉니다 | 06 §3.7·가정 A-D17 |

---

## 1. 창구(엔드포인트) 목록

### 1.1 전체 목록

**Base URL**: `https://api.{배포도메인}/v1` (가정 A-A8)

| # | 동작 | 주소 | 하는 일 | 인증 | 지원 FR | 03 문서 대응 |
|:--:|:--:|---|---|:--:|:--:|:--:|
| **EP-01** | POST | `/devices` | 익명 기기 식별자를 등록하고 별명을 발급받는다 | 불필요 | FR-11 | API-10 |
| **EP-02** | GET | `/me` | 내 별명·소속 건물·**현재 레벨·다음 레벨까지 남은 횟수**·뱃지 요약을 본다 | 필요 | FR-06·07 | API-08 |
| **EP-03** | PATCH | `/me` | 소속 건물을 고르거나 바꾼다 | 필요 | FR-07·08 | (신규) |
| **EP-04** | DELETE | `/me` | 내 데이터 전체 삭제를 요청한다 | 필요 | FR-09 | (신규) |
| **EP-05** | GET | `/buildings` | 고를 수 있는 기숙사 건물 목록 | 불필요 | FR-07·08 | API-05 |
| **EP-06** | GET | `/categories` | 7대 분류 공통코드 (이름·아이콘·색) | 불필요 | FR-02·03 | (신규, D-6) |
| **EP-07** | GET | `/guides` | 분류별 기본 배출 안내 문구 + 행동 단계 | 불필요 | FR-03 | API-02 |
| **EP-08** | GET | `/cautions` | "주의" 품목 목록과 경고·이유 문구 | 불필요 | FR-04 | API-03 |
| **EP-09** | GET | `/rules` | 우리 건물 규정(덮어쓸 문구) | 불필요 | FR-08 | API-04 |
| **EP-10** | GET | `/bundle` | 위 4종(EP-06~09)을 **한 번에** 내려받는다 (오프라인 대비) | 불필요 | FR-03·04·08 | (신규) |
| **EP-11** | GET | `/model/latest` | 최신 AI 모델 파일 정보·내려받기 주소 | 불필요 | FR-02 | API-01 |
| **EP-12** | POST | `/records` | 배출 기록 1건 등록 + 레벨 진행(내부 포인트 적립) + 뱃지 판정 | 필요 | FR-06·07·09 | API-06 |
| **EP-13** | GET | `/records` | 내 배출 기록 목록 (조건·20건씩) | 필요 | FR-09 | API-07 |
| **EP-14** | GET | `/records/{recordId}` | 배출 기록 1건 상세 (그때 받은 안내 포함) | 필요 | FR-09 | (신규) |
| **EP-15** | DELETE | `/records/{recordId}` | 내 배출 기록 1건 삭제 | 필요 | FR-09 | (신규) |
| **EP-16** | GET | `/rankings/weekly` | 우리 기숙사 이번 주 순위표 (**보조 기능**) | 필요 | FR-07 | API-09 |
| **EP-17** | GET | `/badges` | 뱃지 5종 카탈로그(종류·조건 힌트·진행도)와 내 획득 여부 | 필요 | FR-07 | API-08 |
| **EP-18** | GET | `/health` | 서버가 살아 있는지 확인 | 불필요 | (운영) | (신규) |

### 1.2 03 기능명세서 개략 목록(API-01~10) 반영 점검

| 03 문서 | 가안 주소 | 본 문서 | 변경 여부 | 사유 |
|:--:|---|:--:|---|---|
| API-01 | `GET /model/latest` | EP-11 | 그대로 | — |
| API-02 | `GET /guides` | EP-07 | 그대로 | — |
| API-03 | `GET /cautions` | EP-08 | 그대로 | — |
| API-04 | `GET /rules?building=` | EP-09 | 파라미터명만 `buildingCode`로 | 06 문서 `building_code` 칸과 이름을 맞춤 |
| API-05 | `GET /buildings` | EP-05 | 그대로 | — |
| API-06 | `POST /records` | EP-12 | 그대로 | 멱등 처리 추가 (FR-06 중복 적립 차단) |
| API-07 | `GET /records` | EP-13 | 그대로 | — |
| API-08 | `GET /me/points` | EP-02·17 | **분리** | 레벨·별명·소속은 `/me`에, 뱃지 목록은 `/badges`에. 한 창구가 너무 많은 일을 하지 않게. (v1.3) 이름에 "points"가 들어간 창구를 두지 않아 점수 비노출(NFR-29)과도 맞음 |
| API-09 | `GET /ranking/weekly?building=` | EP-16 | `/rankings/weekly` | 목록을 돌려주는 창구는 복수형으로 통일 |
| API-10 | FR-11 기기 등록·식별·초기화 | EP-01 | **확정(가정)** | 가정 A-A1 — `POST /devices` |
| — | (신규 8건) | EP-03·04·06·10·14·15·17·18 | 추가 | 03 문서 FR 예외·NFR을 실제로 지키려면 필요 (§1.3) |

### 1.3 03 문서에 없던 창구를 추가한 이유

| 창구 | 추가 이유 (근거) |
|---|---|
| EP-03 `PATCH /me` | FR-07 예외 "소속 기숙사를 아직 안 고름" / FR-08 입력 "사용자가 고른 소속 건물" — **고르는 동작**을 받을 창구가 필요 |
| EP-04 `DELETE /me` | FR-09 예외 "사용자가 기록 삭제를 요청" 의 전체 삭제판. NFR-21 개인정보 최소화의 실행 수단 |
| EP-06 `GET /categories` | 06 데이터모델 D-6(분류 공통코드)이 서버에 있는데 내려줄 창구가 없었음. 분류명·아이콘·색을 앱에 박아 두면 바뀔 때 앱을 다시 배포해야 함 |
| EP-10 `GET /bundle` | NFR-09 오프라인 동작 + NFR-08 첫 실행 속도. 앱 시작 때 4번 호출하는 대신 **1번**에 받아 기기에 보관 (FR-08 처리 2 "기기에 보관") |
| EP-14 `GET /records/{id}` | FR-09 출력 "개별 기록을 누르면 그때 받았던 안내 문구를 다시 본다" |
| EP-15 `DELETE /records/{id}` | FR-09 예외 "본인 기록만 삭제 가능" |
| EP-17 `GET /badges` | FR-07 출력 "획득한 뱃지 목록과 **아직 못 받은 뱃지의 달성 조건**" — 못 받은 뱃지까지 보여주려면 전체 목록이 필요 |
| EP-18 `GET /health` | NFR-10 가동률 99% 확인 수단 (11 운영·배포에서 사용) |

> **(v1.3) 레벨·뱃지 개편으로 새 창구가 필요한가? — 아니오.** 레벨은 "누적 유효 배출 횟수에서 계산하는 값"(06 §3.8)이라 내 정보(EP-02)와 기록 등록(EP-12) 응답에 담으면 되고, 뱃지 카탈로그는 기존 EP-17을 보강하면 됩니다. 창구를 늘리면 앱 호출 수와 시험 항목만 늘어나므로 **EP-19 이후는 추가하지 않았습니다.** 엔드포인트 번호(EP-01~EP-18)도 그대로입니다.

> **(v1.5) FR-10 수거 요일 때문에 새 창구가 필요한가? — 아니오** (v1.5 결론). **v1.7: FR-10 자체가 2026-10-09 폐기**되어 EP-09·EP-10에 더했던 `collectionSchedule`도 뺐습니다(이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음).

---

## 2. 요청 · 응답 스키마

> **읽는 법** — 각 창구마다 ① 무엇을 보내는지 ② 무엇을 돌려받는지 ③ 06 데이터모델의 어느 표에서 나온 값인지를 적었습니다.
> 표기: **필수** ✅ = 반드시 보내야 함 · (빈칸) = 없어도 됨

### 공통 요청 헤더

| 헤더 | 필수 | 값 | 설명 |
|---|:--:|---|---|
| `Content-Type` | POST·PATCH만 ✅ | `application/json; charset=utf-8` | 본문이 JSON임을 알림 |
| `X-Device-Id` | 인증 필요 창구 ✅ | UUID | **익명 기기 식별자** (가정 A-A1). 06 `app_user.device_uuid` |
| `X-App-Version` | | 예: `1.0.3` | 앱 버전. 오류 분석용 (12 관측·로깅) |
| `If-None-Match` | | ETag 값 | 기준 데이터 조회 시 "안 바뀌었으면 안 받겠다" (가정 A-A7) |
| `Idempotency-Key` | EP-12 권장 | UUID | 중복 요청 차단. 없으면 본문의 `clientSessionId`로 대신 판정 |

### 공통 응답 헤더

| 헤더 | 언제 | 설명 |
|---|---|---|
| `ETag` | 기준 데이터 조회 성공 시 | 이 데이터의 판(版) 식별값. 다음 요청에 `If-None-Match`로 그대로 돌려보내면 됨 |
| `X-Request-Id` | 항상 | 요청 1건의 추적 번호. 오류 문의 시 이 값을 알려주면 서버 로그에서 찾을 수 있음 |

### 공통 객체 `levelProgress` — 레벨 진행 (v1.3 신설, FR-06)

레벨 정보를 내려주는 모든 창구(EP-01·02·03·12)가 **같은 모양**으로 씁니다 (가정 A-A10). 레벨은 저장된 값이 아니라 **누적 유효 배출 횟수로 계산한 값**입니다 (06 §3.8, 가정 A-D9).

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `levelCode` | string | 현재 레벨 코드 `LV1`~`LV5` | §3.8 레벨 코드 |
| `levelNumber` | integer(1~5) | 화면의 "Lv.2" 숫자 | §3.8 |
| `levelName` | string | 레벨 이름 (예: `풀잎`) | §3.8 |
| `validDisposalCount` | integer | **누적 유효 배출 횟수** (하루 상한 이내 [배출 완료] 수) | `point_ledger.valid_seq` 최댓값 |
| `nextLevelCode` | string \| null | 다음 레벨 코드. 최고 레벨이면 `null` | §3.8 |
| `nextLevelName` | string \| null | 다음 레벨 이름 (예: `나무`) | §3.8 |
| `remainingToNextLevel` | integer \| null | **다음 레벨까지 남은 횟수** = 다음 레벨 필요 횟수 − 누적 횟수. 최고 레벨이면 `null` | 계산값 |
| `isMaxLevel` | boolean | **최고 레벨(Lv.5 지구 지킴이) 여부.** `true`면 앱은 "다음 레벨까지 N번" 대신 "최고 레벨이에요"를 보여줌 | 계산값 |

```json
"levelProgress": {
  "levelCode": "LV2", "levelNumber": 2, "levelName": "풀잎",
  "validDisposalCount": 12,
  "nextLevelCode": "LV3", "nextLevelName": "나무",
  "remainingToNextLevel": 3,
  "isMaxLevel": false
}
```

### ~~공통 객체 `collectionSchedule` — 수거 요일·배출 시간 규칙~~ — 폐기 (2026-10-09)

> **폐기 (2026-10-09, 팀 결정)** — 03 FR-10·06 T-15 폐기로 이 공통 객체를 없앱니다. EP-09·EP-10 응답에서도 뺐습니다. 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음. 창구 번호(EP-01~EP-18)는 그대로입니다.

### v1.2 → v1.3 응답 항목 변경 대조표 (호환성 점검)

> 아직 구현 전(6주차 구현)이라 이미 배포된 앱이 없으므로, 주소 버전(`/v1`)은 그대로 두고 항목만 바꿉니다. 구현이 시작된 뒤 이런 변경이 생기면 `/v2`를 검토합니다 (가정 A-A2). 요청 항목은 바뀐 것이 없습니다.

| 창구 | 빠진 항목 (v1.2) | 들어온 항목 (v1.3) | 이유 |
|---|---|---|---|
| EP-01 기기 등록 | `totalPoints` | `levelProgress` | NFR-29 |
| EP-02·03 내 정보 | `totalPoints`, `thisWeekPoints`, `lastWeekPoints`, `nextBadge.remaining` | `levelProgress`, `badgeTotal`, `nextBadge.conditionText`·`progress`·`target` | NFR-29, 03 FR-06 출력(현재 레벨·남은 횟수) |
| EP-12 기록 등록 | `pointsAwarded`, `pointReason`, `totalPoints`, `nextBadge` | `countedForLevel`, `levelProgress`, `levelUp`, `reachedLevel`, `newBadges[].badgeKind`·`iconKey` | 03 FR-06·07 출력, NFR-29·30, 멱등 응답 복원 |
| EP-13·14 기록 목록·상세 | `items[].pointsAwarded` | `items[].countedForLevel`, `items[].reachedLevel`, `items[].newBadges[]` | 03 FR-09 출력 "점수 숫자는 표시하지 않는다" |
| EP-15 기록 삭제 | `pointsRevoked` | `achievementsRevoked` (항상 `false`) | 06 가정 A-D3 (v1.4) |
| EP-16 주간 랭킹 | `top[].weeklyPoints`, `me.weeklyPoints` | `me.weeklyDisposalCount` | 03 FR-07 (점수 숫자를 주된 지표로 쓰지 않음, 5명 미만이면 내 배출 횟수) |
| EP-17 뱃지 | — | `ownedCount`, `totalCount`, `badgeKind`, `badgeKindName`, `displayOrder`, `progressUnit` | 03 FR-07 뱃지 5종 카탈로그 |
| **(v1.5 → v1.7)** EP-09 규정 · EP-10 묶음 | `collectionSchedule` (v1.7, 2026-10-09 폐기) | — | v1.5에서 추가했다가 FR-10 폐기로 다시 뺌. 아직 배포 전이라 호환성 영향 없음 |

---

### EP-01. `POST /v1/devices` — 기기 등록 (익명 식별자)

앱을 처음 열었을 때 **딱 한 번** 부릅니다. 이미 등록된 식별자로 다시 부르면 기존 정보를 그대로 돌려줍니다(멱등).

**요청 본문**

| 항목 | 자료형 | 필수 | 설명 | 06 대응 |
|---|---|:--:|---|---|
| `deviceUuid` | string(uuid) | ✅ | 기기가 스스로 만든 임의 식별자. **서버가 아니라 기기가 만듭니다** | `app_user.device_uuid` |
| `buildingCode` | string(20) | | 처음부터 건물을 골랐다면 함께 보냄 | `building.building_code` |

**응답 본문 (201 Created / 이미 있으면 200 OK)**

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `deviceUuid` | string(uuid) | 등록된 식별자 | `app_user.device_uuid` |
| `nickname` | string(30) | **서버가 자동 생성한 별명** (06 가정 A-D2) | `app_user.nickname` |
| `buildingCode` | string \| null | 소속 건물. 안 골랐으면 `null` | `app_user.building_id` |
| `levelProgress` | object | 레벨 진행 (§2 공통 객체). 새 기기는 `LV1` 새싹·누적 0번·다음 레벨까지 5번 | 계산값 (06 §3.8) |
| `createdAt` | string(datetime) | 등록 시각 | `app_user.created_at` |
| `isNew` | boolean | 이번에 새로 만들어졌는가 (`true`) / 이미 있었는가 (`false`) | — |

> **왜 기기가 UUID를 만드나** — 서버가 발급하면 "누구에게 어떤 번호를 줬는지" 서버가 알게 됩니다. 기기가 만들어 알려주면 서버는 그저 받은 값을 저장할 뿐이라, 수집 정보가 한 단계 더 줄어듭니다 (NFR-21 취지).

---

### EP-02. `GET /v1/me` — 내 정보 (FR-06·07)

홈·마이페이지의 "Lv.2 풀잎 · 다음 레벨까지 3번" 진행 표시에 씁니다 (03 3.8절).

**요청**: 헤더 `X-Device-Id`만. 본문 없음.

**응답 본문 (200 OK)**

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `nickname` | string | 내 별명 | `app_user.nickname` |
| `buildingCode` | string \| null | 소속 건물 코드 | `building.building_code` |
| `buildingName` | string \| null | 소속 건물 이름 | `building.building_name` |
| `levelProgress` | object | **현재 레벨(코드·이름)·누적 유효 배출 횟수·다음 레벨까지 남은 횟수·최고 레벨 여부** (§2 공통 객체) | `point_ledger.valid_seq` 최댓값 + §3.8 |
| `badgeCount` | integer | 보유 뱃지 수 | `user_badge` 건수 |
| `badgeTotal` | integer | 전체 뱃지 수 (현재 5) — "뱃지 2/5" 표시용 | `badge` 활성 건수 |
| `nextBadge` | object \| null | 가장 가까운 미획득 뱃지 1개 (진행률이 가장 높은 것, 같으면 `displayOrder` 순). 모두 받았으면 `null` | `badge` + 계산값 |
| `nextBadge.badgeCode` | string | 뱃지 코드 | `badge.badge_code` |
| `nextBadge.badgeName` | string | 뱃지 이름 | `.badge_name` |
| `nextBadge.conditionText` | string | 조건 힌트 (예: `"주의" 품목을 10번 올바르게 배출하면 받아요`) | `.condition_text` |
| `nextBadge.progress` | integer | 현재 달성 수치 (예: 4) | 계산값 (EP-17과 같은 규칙) |
| `nextBadge.target` | integer | 목표 수치 (예: 10) | `.condition_value` |
| `totalRecords` | integer | 내 총 배출 건수 | `disposal_record` 건수 |

> **(v1.3) 점수 항목을 뺀 이유** — v1.2의 `totalPoints`·`thisWeekPoints`·`lastWeekPoints`는 홈·마이페이지의 주된 지표가 되던 값입니다. NFR-29(점수를 주된 지표로 보여주는 화면 0개)에 맞춰 응답에서 뺐습니다. 내부 점수는 서버에 그대로 저장되며, 주간 순위 변화는 EP-16(`me.rankDelta`)에서 봅니다.

---

### EP-03. `PATCH /v1/me` — 소속 건물 선택·변경 (FR-07·08)

**요청 본문**

| 항목 | 자료형 | 필수 | 설명 |
|---|---|:--:|---|
| `buildingCode` | string(20) \| null | ✅ | 고른 건물 코드. `null`이면 소속 해제 |

**응답 (200 OK)**: EP-02와 같은 형태

> **주의** — 소속을 바꿔도 **과거 기록의 건물은 바뀌지 않습니다.** 06 `disposal_record.building_id`에 배출 당시 건물을 따로 저장해 뒀기 때문입니다. 지난 주 랭킹이 뒤늦게 흔들리지 않습니다.

---

### EP-04. `DELETE /v1/me` — 내 데이터 전체 삭제 요청

**요청**: 헤더 `X-Device-Id`. 본문 없음.

**응답 (202 Accepted)**

| 항목 | 자료형 | 설명 |
|---|---|---|
| `status` | string | `ACCEPTED` |
| `deletedAt` | string(datetime) | 삭제 표시 시각 (06 `app_user.deleted_at`) |
| `message` | string | 안내 문구 |

> **바로 완전 삭제(200)가 아니라 접수(202)인 이유** — 06 가정 A-D3에 따라 우선 논리 삭제로 표시하고, 실제 파기 시점·절차는 **09 보안·개인정보 설계서**에서 정합니다. 여기서 임의로 "즉시 영구 삭제"라고 적으면 09 문서와 어긋날 수 있습니다.

---

### EP-05. `GET /v1/buildings` — 건물 목록 (FR-07·08)

**요청 쿼리 파라미터**

| 이름 | 자료형 | 필수 | 기본값 | 설명 |
|---|---|:--:|---|---|
| `campusCode` | string | | 전체 | 특정 캠퍼스만 보기 |

**응답 (200 OK)** — `items` 배열

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `items[].buildingCode` | string | 건물 코드 | `building.building_code` |
| `items[].buildingName` | string | 건물 이름 | `building.building_name` |
| `items[].note` | string \| null | **(v1.4) 건물 옆에 작게 보여줄 보조 안내 글자.** 없으면 `null`. **표시 전용** — 앱은 순위·권한 판단에 쓰지 않음 (06 가정 A-D12) | `building.note` |
| `items[].campusName` | string | 캠퍼스 이름 | `campus.campus_name` |
| `items[].hasCustomRule` | boolean | 이 건물에 전용 규정이 있는가 (FR-08 "순천시 기준이에요" 표시 판단) | `building_rule` 존재 여부 |

- 목록은 06 `building.display_order` 순서로 내려보냅니다. 현재 대상은 **국립순천대학교 기숙사 5곳**(06 T-11 초기 데이터 5행)입니다.

**응답 예시 (200 OK)** — `hasCustomRule` 값은 설명용 예시입니다.
```json
{
  "items": [
    { "buildingCode": "DORM-A", "buildingName": "진리관", "note": null,                  "campusName": "본교 캠퍼스", "hasCustomRule": true  },
    { "buildingCode": "DORM-B", "buildingName": "웅지관", "note": "남녀 함께 쓰는 기숙사", "campusName": "본교 캠퍼스", "hasCustomRule": false },
    { "buildingCode": "DORM-C", "buildingName": "청운관", "note": null,                  "campusName": "본교 캠퍼스", "hasCustomRule": false },
    { "buildingCode": "DORM-D", "buildingName": "향림관", "note": null,                  "campusName": "본교 캠퍼스", "hasCustomRule": false },
    { "buildingCode": "DORM-E", "buildingName": "창조관", "note": null,                  "campusName": "본교 캠퍼스", "hasCustomRule": false }
  ]
}
```
> 앱은 웅지관 이름 옆에 "남녀 함께 쓰는 기숙사"를 작게 보여주고, `note`가 `null`인 건물은 아무것도 붙이지 않습니다.

---

### EP-06. `GET /v1/categories` — 7대 분류 공통코드 (FR-02·03)

**응답 (200 OK)** — `items` 배열 (활성 분류만, `displayOrder` 순)

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `items[].categoryCode` | string(2) | `C1`~`C7` | `waste_category.category_code` |
| `items[].categoryName` | string | 분류명 (예: `플라스틱`) | `.category_name` |
| `items[].iconKey` | string | 아이콘 이름 | `.icon_key` |
| `items[].colorHex` | string(7) | 대표 색 (NFR-15 명암비 통과 값) | `.color_hex` |
| `items[].displayOrder` | integer | 정렬 순서 | `.display_order` |

---

### EP-07. `GET /v1/guides` — 배출 안내 문구 (FR-03)

**요청 쿼리 파라미터**

| 이름 | 자료형 | 필수 | 기본값 | 설명 |
|---|---|:--:|---|---|
| `categoryCode` | string(2) | | 전체 | 특정 분류만 보기 |

**응답 (200 OK)** — `items` 배열

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `items[].categoryCode` | string(2) | 분류코드 | `disposal_guide.category_code` |
| `items[].headline` | string | 한 줄 요약 | `.headline` |
| `items[].steps` | array\<object\> | 행동 단계 목록 (순서대로) | `guide_step` |
| `items[].steps[].order` | integer | 몇 번째 단계 | `.step_order` |
| `items[].steps[].text` | string | 할 행동 | `.step_text` |
| `items[].reasonText` | string | **왜 그런지 이유** | `.reason_text` |
| `items[].sourceLabel` | string | 출처 (예: `전국 공통 기준`) | `.source_label` |
| `items[].revision` | integer | 문구 판(版) 번호 | `.revision` |
| `disclaimer` | string | 하단 고정 문구 — `"AI 판정은 참고이며 최종 판단은 사용자입니다"` (NFR-24) | 고정값 |

---

### EP-08. `GET /v1/cautions` — "주의" 품목 (FR-04)

**응답 (200 OK)** — `items` 배열 (활성 품목만)

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `items[].cautionId` | integer | 품목 번호 | `caution_item.caution_id` |
| `items[].itemName` | string | 품목명 (예: `영수증`) | `.item_name` |
| `items[].misunderstoodAsCode` | string(2) | 사람들이 착각하는 분류 | `.misunderstood_as_code` |
| `items[].actualCategoryCode` | string(2) | 실제 배출처 | `.actual_category_code` |
| `items[].cautionLevel` | string | `CAUTION` / `DANGER` | `.caution_level` |
| `items[].misconceptionText` | string | 오해-실제 대비 문구 | `.misconception_text` |
| `items[].reasonText` | string | 왜 그런지 | `.reason_text` |
| `items[].safetyText` | string \| null | **위험 등급일 때 먼저 보여줄 안전 안내** | `.safety_text` |
| `items[].askBackText` | string \| null | AI가 구분 못 할 때 되묻는 한 줄 | `.ask_back_text` |

> **(v1.5) 이유 복습 카드(FR-04 출력, SCR-08 ⑤)** — 앱은 배출 완료 시트에서 `cautionLevel`이 `CAUTION`·`DANGER`인 품목이면 이 `reasonText`를 "기억해 두세요" 카드 1장으로 보여줍니다(일반 품목은 안 보임, 버튼 없음). **새 항목·새 창구 없음**, EP-12 요청·응답도 그대로입니다(A-A16). 서버가 꺼져 있어도 기기에 보관된 EP-10 `cautions`로 카드가 나옵니다.

---

### EP-09. `GET /v1/rules` — 건물 규정 (FR-08)

**요청 쿼리 파라미터**

| 이름 | 자료형 | 필수 | 기본값 | 설명 |
|---|---|:--:|---|---|
| `buildingCode` | string(20) | ✅ | — | 건물 코드 |
| `asOf` | string(date) | | 오늘 | 이 날짜 기준으로 유효한 규정만 (FR-08 예외 "적용 시작일이 미래면 적용 안 함") |

**응답 (200 OK)**

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `buildingCode` | string | 건물 코드 | `building.building_code` |
| `buildingName` | string | 건물 이름 | `.building_name` |
| `hasCustomRule` | boolean | 전용 규정 존재 여부. `false`면 앱이 "순천시 기준이에요" 표시 | 계산값 |
| `items[].ruleId` | integer | 규정 번호 (기록에 `appliedRuleId`로 남김) | `building_rule.rule_id` |
| `items[].categoryCode` | string(2) | 덮어쓸 분류 | `.category_code` |
| `items[].overrideText` | string | 덮어쓸 안내 문구 | `.override_text` |
| `items[].sourceLabel` | string | 출처 (예: `진리관 2026-09 기준`) | `.source_label` |
| `items[].effectiveFrom` | string(date) | 적용 시작일 | `.effective_from` |

> **적용 시작일이 미래인 규정은 응답에 아예 담지 않습니다.** 앱이 판단하게 두면 앱 버전마다 다르게 동작할 수 있어, 서버에서 걸러 내보냅니다 (FR-08 예외).

---

### EP-10. `GET /v1/bundle` — 기준 데이터 한 번에 받기 (NFR-08·09)

앱 시작 시 EP-06·07·08·09를 각각 부르는 대신 **한 번**에 받습니다.

**요청 쿼리 파라미터**

| 이름 | 자료형 | 필수 | 설명 |
|---|---|:--:|---|
| `buildingCode` | string(20) | | 소속 건물. 없으면 건물 규정은 빈 배열 |

**응답 (200 OK)**

| 항목 | 자료형 | 설명 |
|---|---|---|
| `bundleVersion` | string | 이 묶음의 판 식별값. 응답 헤더 `ETag`와 같은 값 |
| `generatedAt` | string(datetime) | 만들어진 시각 |
| `categories` | array | EP-06 응답의 `items` |
| `guides` | array | EP-07 응답의 `items` |
| `cautions` | array | EP-08 응답의 `items` |
| `rules` | object | EP-09 응답 전체 (건물 미지정이면 빈 규정) |
| `disclaimer` | string | `"AI 판정은 참고이며 최종 판단은 사용자입니다"` |

**304 Not Modified** — 요청에 `If-None-Match`로 보낸 값이 서버의 현재 판과 같으면 **본문 없이 304**만 돌려줍니다. 데이터를 아끼고 앱 시작이 빨라집니다.

> **오프라인 대비** — 앱은 이 응답을 **기기에 통째로 보관**합니다(FR-08 처리 2). 그래서 네트워크가 없어도 FR-01~FR-05가 동작합니다(NFR-09, NFR-11 "서버가 죽어도 판정·안내는 계속"). (v1.5) FR-04 이유 복습 카드도 보관본만으로 동작합니다.

---

### EP-11. `GET /v1/model/latest` — 최신 AI 모델 정보 (FR-02)

**응답 (200 OK)**

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `modelVersion` | string | 모델 버전 (예: `v0.3`) | `ai_model_release.model_version` |
| `fileUrl` | string(url) | 모델 파일(TFLite) 주소 | `.file_url` |
| `fileSizeBytes` | integer | 파일 크기 (NFR-08 20MB 이하 확인) | `.file_size_bytes` |
| `checksumSha256` | string(64) | **파일이 깨지지 않았는지 확인하는 검사값** (FR-02 예외 "모델 깨짐") | `.checksum_sha256` |
| `inputSize` | integer | 모델 입력 크기 (FR-01 전처리, 예: 224) | `.input_size` |
| `releasedAt` | string(datetime) | 배포 시각 | `.released_at` |

> **모델 파일 자체는 이 창구가 주지 않습니다.** 주소만 알려주고, 앱은 그 주소에서 따로 내려받습니다. 큰 파일을 API 서버가 직접 내보내면 무료 등급 서버가 버티지 못합니다 (02 기획서 7.2 비용 제약).

---

### EP-12. `POST /v1/records` — 배출 기록 등록 + 레벨 진행 (FR-06·07·09) ★핵심

이 서비스에서 **가장 중요한 창구**입니다. 한 번의 호출로 ① 기록 저장 ② 내부 포인트 적립과 유효 배출 순번 부여(하루 상한 판정) ③ 레벨 계산·레벨업 판정 ④ 뱃지 판정이 **한 묶음으로** 처리됩니다 (06 §4.3 트랜잭션). 응답에는 점수 대신 **레벨 진행과 이번에 생긴 성취(레벨업·새 뱃지)** 를 담습니다 (NFR-29).

**요청 본문**

| 항목 | 자료형 | 필수 | 설명 | 06 대응 |
|---|---|:--:|---|---|
| `clientSessionId` | string(uuid) | ✅ | **기기가 만든 세션 번호.** 같은 값으로 두 번 오면 1건만 저장 (중복 적립 차단) | `disposal_record.client_session_id` |
| `categoryCode` | string(2) | ✅ | 최종 분류 `C1`~`C7` | `.category_code` |
| `confidencePct` | integer(0~100) | | 1순위 신뢰도. `decisionSource=MANUAL`이면 생략 가능 | `.confidence_pct` |
| `confidenceBand` | string | ✅ | `HIGH`/`MEDIUM`/`LOW` | `.confidence_band` |
| `secondCategoryCode` | string(2) | | 2순위 분류 | `.second_category_code` |
| `secondConfidencePct` | integer(0~100) | | 2순위 신뢰도 | `.second_confidence_pct` |
| `decisionSource` | string | ✅ | `AI` / `MANUAL` | `.decision_source` |
| `retakeCount` | integer | ✅ | 다시 찍은 횟수 (기본 0) | `.retake_count` |
| `cautionId` | integer | | "주의" 판정이 붙은 품목 번호 | `.caution_id` |
| `cautionLevel` | string | ✅ | `NONE`/`CAUTION`/`DANGER` | `.caution_level` |
| `buildingCode` | string(20) | | 배출 당시 건물 | `.building_id` |
| `appliedRuleId` | integer | | 적용된 건물 규정 번호 | `.applied_rule_id` |
| `guideRevision` | integer | | 이때 본 안내 문구 판 번호 | `.guide_revision` |
| `inferenceMs` | integer | | 기기 판정 소요 시간(밀리초). NFR-05 측정용 | `.inference_ms` |
| `disposedAt` | string(datetime) | ✅ | 사용자가 [배출 완료]를 누른 시각. **오프라인 후 지연 전송 대비** | `.disposed_at` |

> **여기에 이미지·파일·사진 주소 항목이 없다는 점을 확인하세요.** 서버로 가는 것은 코드와 숫자뿐입니다 (NFR-19).

**응답 본문 (201 Created / 중복 요청이면 200 OK)**

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `recordId` | integer | 저장된 기록 번호 | `disposal_record.record_id` |
| `duplicated` | boolean | 이미 저장돼 있던 요청인가. `true`면 **아무것도 새로 쌓거나 지급하지 않고** 처음 결과를 다시 돌려줌 | 계산값 |
| `countedForLevel` | boolean | 이 세션이 **유효 배출로 인정돼 레벨 횟수에 들어갔는가**. 하루 상한 초과면 `false` | `point_ledger.valid_seq` 있음 여부 |
| `dailyCapReached` | boolean | 하루 상한에 닿았는가 (FR-06 예외 "오늘 레벨 반영은 여기까지예요") | 계산값 |
| `dailyRemaining` | integer | 그날 남은 레벨 반영 가능 횟수 | 계산값 (`earned_date` 기준) |
| `levelProgress` | object | 이 세션 처리 **직후**의 레벨 진행 (§2 공통 객체) | `valid_seq` + §3.8 |
| `levelUp` | boolean | **이번 세션으로 레벨업했는가.** 누적 횟수가 경계값(5·15·30·50번)에 도달한 세션에서만 `true`. 최고 레벨 이후·상한 초과 세션은 항상 `false` | `valid_seq`가 경계값과 같은가 |
| `reachedLevel` | object \| null | 레벨업했을 때 새 레벨. 아니면 `null` | §3.8 |
| `reachedLevel.levelCode` / `.levelName` | string | 예: `LV3` / `나무` → 바텀시트 "Lv.3 나무가 되었어요!" | §3.8 |
| `newBadges` | array\<object\> | **이번 세션으로 새로 받은 뱃지** (없으면 빈 배열) | `user_badge` (`record_id` = 이 기록) |
| `newBadges[].badgeCode` | string | 뱃지 코드 | `badge.badge_code` |
| `newBadges[].badgeName` | string | 뱃지 이름 | `.badge_name` |
| `newBadges[].badgeKind` | string | `START`/`HABIT`/`SKILL`/`EXPLORE` | `.badge_kind` |
| `newBadges[].iconKey` | string | 아이콘 | `.icon_key` |

> **바텀시트를 띄우는 조건** — `levelUp`이 `true`이거나 `newBadges`가 비어 있지 않으면, 배출 완료 직후 바텀시트 **1장**에 함께 보여줍니다 (03 FR-06·07 출력).
> **점수 항목이 없는 이유** — 내부 점수(10점·+5점)는 06 `point_ledger`에 저장되지만 응답에는 담지 않습니다 (NFR-29, 가정 A-A9).

**중복 요청 처리 규칙 — 멱등 (FR-06 완료 판단 기준 ①, NFR-30)**

| 상황 | 서버 동작 | 응답 |
|---|---|---|
| 처음 오는 `clientSessionId` | 저장 + 내부 적립 + 순번 부여 + 레벨업·뱃지 판정 | `201`, `duplicated:false` |
| 같은 `clientSessionId` 재요청 (연타·새로고침·오프라인 재전송) | **아무것도 새로 쓰지 않음** — 레벨 횟수·뱃지·내부 점수 중복 지급 0건 | `200`, `duplicated:true`, **나머지 항목은 처음 응답과 똑같음** (아래 복원 규칙) |
| 같은 `clientSessionId`인데 **내용이 다름** | 거부 | `409 SESSION_CONFLICT` |

**재전송 응답 복원 규칙** — 서버는 응답 전체를 따로 보관하지 않고, 06에 남은 "그 세션의 사실"로 처음 응답을 다시 만듭니다 (06 §4.3).

| 항목 | 다시 만드는 근거 |
|---|---|
| `countedForLevel` | 그 세션 장부 줄에 `valid_seq`가 있는가 |
| `levelProgress`, `levelUp`, `reachedLevel` | 그 세션의 `valid_seq`(상한 초과 세션이면 그 직전까지의 최대 순번)와 레벨표 |
| `dailyCapReached`, `dailyRemaining` | 그 세션의 `earned_date`에 그 세션까지 쌓인 유효 세션 수 |
| `newBadges` | `user_badge` 중 `record_id`가 그 기록인 줄 (06 IX-17) |

> 그래서 **같은 세션은 몇 번을 보내도 같은 레벨업·같은 새 뱃지**가 돌아오지만, 지급은 처음 한 번뿐입니다. 앱은 `clientSessionId`별로 "바텀시트를 이미 보여줬는지"를 기억해 두고, 이미 보여준 세션이면 다시 띄우지 않습니다. 반대로 첫 응답을 못 받은 채(네트워크 끊김) 재전송으로 처음 받은 경우에는 **그때 한 번** 띄웁니다 (가정 A-A11). 재전송 응답의 `levelProgress`는 **그 세션 당시** 값이므로, 앱은 이어서 EP-02로 최신 값을 다시 받습니다.

---

### EP-13. `GET /v1/records` — 내 배출 기록 목록 (FR-09)

**요청 쿼리 파라미터**

| 이름 | 자료형 | 필수 | 기본값 | 설명 |
|---|---|:--:|---|---|
| `from` | string(date) | | 제한 없음 | 조회 시작일 |
| `to` | string(date) | | 오늘 | 조회 종료일 |
| `categoryCode` | string(2) | | 전체 | 분류로 걸러내기 |
| `cautionOnly` | boolean | | `false` | **"주의" 품목만 보기** |
| `cursor` | string | | 없음 | 이어 보기 위치. 이전 응답의 `nextCursor`를 그대로 넣음 |
| `limit` | integer(1~50) | | `20` | 한 번에 받을 건수 (FR-09 "20건씩") |

**응답 (200 OK)**

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `items[].recordId` | integer | 기록 번호 | `disposal_record.record_id` |
| `items[].disposedAt` | string(datetime) | 배출 시각 | `.disposed_at` |
| `items[].categoryCode` | string(2) | 분류코드 | `.category_code` |
| `items[].categoryName` | string | 분류명 | `waste_category.category_name` |
| `items[].cautionLevel` | string | `NONE`/`CAUTION`/`DANGER` | `.caution_level` |
| `items[].confidencePct` | integer \| null | 신뢰도 | `.confidence_pct` |
| `items[].decisionSource` | string | `AI`/`MANUAL` | `.decision_source` |
| `items[].countedForLevel` | boolean | 레벨 횟수에 들어간 배출인가 (하루 상한 초과면 `false`) | `point_ledger.valid_seq` 있음 여부 |
| `items[].reachedLevel` | object \| null | **그 배출로 생긴 레벨업** (`levelCode`·`levelName`). 없으면 `null` | `valid_seq` + 06 §3.8 |
| `items[].newBadges[]` | array\<object\> | **그 배출로 받은 새 뱃지** (`badgeCode`·`badgeName`). 없으면 빈 배열 | `user_badge.record_id` (06 IX-17) |
| `nextCursor` | string \| null | 다음 페이지 위치. `null`이면 끝 | — |
| `hasMore` | boolean | 더 있는가 | — |
| `summary.monthlyCount` | integer | 이번 달 총 배출 건수 (FR-09 출력 "요약") | 계산값 |
| `summary.topCategoryCode` | string \| null | 가장 많이 배출한 분류 | 계산값 |
| `summary.byCategory[]` | array\<object\> | 분류별 건수·비율 | 계산값 |

> **왜 "몇 페이지"가 아니라 `cursor`인가** — 목록을 보는 도중에 새 기록이 추가되면 "페이지 번호" 방식은 같은 줄이 두 번 보이거나 한 줄이 건너뛰어집니다. 커서 방식은 그런 일이 없습니다. 06 IX-04 인덱스와도 맞습니다.
> **(v1.3) 점수 숫자는 내려주지 않습니다** — 03 FR-09 출력 "점수 숫자는 표시하지 않는다"(NFR-29). 대신 그 배출로 생긴 레벨업·새 뱃지를 함께 줍니다.

---

### EP-14. `GET /v1/records/{recordId}` — 기록 상세 (FR-09)

**경로 변수**: `recordId` (integer)

**응답 (200 OK)** — EP-13의 항목 전부 + 아래 추가

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `secondCategoryCode` | string \| null | 2순위 분류 | `.second_category_code` |
| `retakeCount` | integer | 재촬영 횟수 | `.retake_count` |
| `buildingName` | string \| null | 배출 당시 건물 | `building.building_name` |
| `guide` | object | **그때 받았던 안내 문구** (FR-09 출력) | `disposal_guide` + `guide_step` |
| `guide.headline` | string | 한 줄 요약 | `.headline` |
| `guide.steps[]` | array | 행동 단계 | `guide_step` |
| `guide.reasonText` | string | 이유 | `.reason_text` |
| `guide.sourceLabel` | string | 출처 (건물 규정이 적용됐으면 그 출처) | `.source_label` / `building_rule.source_label` |
| `caution` | object \| null | "주의" 정보 | `caution_item` |

> **문구가 그 사이에 바뀌었다면?** — 06 `disposal_record.guide_revision`에 **그때의 판 번호**를 저장해 뒀습니다. 그 판을 우선 찾아 보여주고, 옛 판이 남아 있지 않으면 현재 문구를 보여주면서 `guide.isCurrentVersion: false` 표시를 붙입니다.

---

### EP-15. `DELETE /v1/records/{recordId}` — 기록 삭제 (FR-09 예외)

**경로 변수**: `recordId` (integer)

**응답 (200 OK)**

| 항목 | 자료형 | 설명 |
|---|---|---|
| `recordId` | integer | 지운 기록 번호 |
| `deletedAt` | string(datetime) | 삭제 표시 시각 |
| `achievementsRevoked` | boolean | **회수된 성취가 있는가. 항상 `false`** — 레벨 횟수·받은 뱃지·내부 포인트 모두 그대로 (06 가정 A-D3) |
| `message` | string | `"기록을 지웠어요. 이미 오른 레벨과 받은 뱃지는 그대로 남아요."` |

- **남의 기록을 지우려 하면** `403 NOT_RECORD_OWNER` (§4.2)
- 06 가정 A-D3에 따라 **논리 삭제**이며, 레벨·뱃지·내부 포인트·랭킹은 흔들리지 않습니다. 레벨이 내려갔다 다시 오르며 같은 레벨업 알림이 또 뜨는 일도 없습니다 (NFR-30).

---

### EP-16. `GET /v1/rankings/weekly` — 주간 랭킹 (FR-07, 보조 기능)

> **(v1.3) 보조 기능** — 성취의 중심은 레벨·뱃지이고, 랭킹은 "함께하는 재미"를 위한 보조입니다 (03 FR-07). 순위는 서버 내부 주간 점수로 매기되, **점수 숫자는 응답에 담지 않고** 별명·순위만 내려줍니다 (NFR-29·NFR-22).

**요청 쿼리 파라미터**

| 이름 | 자료형 | 필수 | 기본값 | 설명 |
|---|---|:--:|---|---|
| `buildingCode` | string(20) | | 내 소속 건물 | 어느 건물 순위를 볼 것인가 |
| `weekKey` | string(8) | | 이번 주 | `2026-W39` 형식 (06 §3.7) |
| `limit` | integer(1~50) | | `10` | 상위 몇 명까지 (FR-07 "상위 10명") |

**응답 (200 OK)**

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `weekKey` | string | 기준 주 | `weekly_ranking.week_key` |
| `weekStart` / `weekEnd` | string(date) | 주 시작·끝 날짜 (한국 시간 월~일). (v1.5) 실제 경계는 `weekStart` 월요일 00:00:00 ~ `weekEnd` 일요일 24:00 (A-A17) | 계산값 |
| `buildingCode` / `buildingName` | string \| null | 대상 건물. 소속 미선택이면 전체 기준 | `building` |
| `scope` | string | `BUILDING`(우리 건물) / `ALL`(전체, 소속 미선택 시) | 계산값 |
| `participantCount` | integer | 참여자 수 = (v1.5 명확화) 그 주 그 건물에서 **유효 배출을 1번 이상 한 사람 수(나 포함)** | `.participant_count` |
| `isRankingHidden` | boolean | **참여자 5명 미만이면 `true`** — 순위를 숨기고 내 배출 횟수만 보여줌 (FR-07 예외, 09 보안·개인정보 T-08로 3명→5명 상향) | 계산값 |
| `aggregatedAt` | string(datetime) | 마지막 집계 시각 (화면의 "5분 전 기준") | `.aggregated_at` |
| `top[].rankNo` | integer | 순위 | `.rank_no` |
| `top[].nickname` | string | **별명** (실명 아님, NFR-22) | `app_user.nickname` |
| `top[].isMe` | boolean | 나인가 | 계산값 |
| `me.rankNo` | integer \| null | **내 순위 (항상 포함 — FR-07 완료 판단 기준)** | `.rank_no` |
| `me.weeklyDisposalCount` | integer | **이번 주 내 배출 횟수** (유효 배출 세션 수). 참여자 5명 미만이면 순위 대신 이 값을 보여줌 | `point_ledger` 이번 주 `earned_date` 중 `valid_seq`가 있는 줄 수 (06 IX-08) |
| `me.lastWeekRankNo` | integer \| null | 지난 주 순위 | 이전 주 집계 |
| `me.rankDelta` | integer \| null | 순위 변화 (양수=상승) | 계산값 |

**예외 동작 정리 (FR-07)**

| 상황 | 응답 |
|---|---|
| 참여자 5명 미만 | `200` + `isRankingHidden: true`, `top`은 빈 배열, `me`만 채움 (`rankNo`는 `null`, `weeklyDisposalCount`로 "이번 주 내 배출 횟수" 표시) |
| 소속 건물 미선택 | `200` + `scope: "ALL"`, 안내 문구는 앱이 표시 |
| 아직 집계 전인 새 주 | `200` + 순위표 비어 있음·`me.weeklyDisposalCount` 0, `aggregatedAt`은 마지막 집계 시각 |

**(v1.5) 주 경계 확인 (팀 결정 2026-10-07, 06 §3.7)**

| 항목 | 규칙 |
|---|---|
| 한 주 | **한국 시간 월요일 00:00:00 ~ 일요일 24:00**. `weekKey`는 ISO 주 번호(`YYYY-Www`, 월요일 시작) |
| 새 주 시작 | **월요일 자정.** 서버 집계(5분 주기)를 기다리지 않습니다 — 월요일 00:00 이후 `weekKey`를 생략한 요청은 **새 주**로 답하고, 새 주 집계 줄이 아직 없으면 위 "아직 집계 전인 새 주" 줄처럼 `participantCount: 0` → `isRankingHidden: true`, `me.weeklyDisposalCount: 0`으로 답합니다 |
| `me.weeklyDisposalCount` | 집계 표가 아니라 `point_ledger`에서 **요청 때 바로** 셉니다(06 IX-08) → 새 주 첫 배출이 5분 기다리지 않고 바로 1로 보임 |
| 새벽 배출 | 0~3시 배출도 **그 달력 날짜**의 주(예: 월 01:00 배출 = 새 주) |
| 5명 미만 | 이번 주 유효 배출 1번 이상인 사람이 5명 미만이면 순위표 대신 "이번 주 내 배출 N번" (FR-07 예외) |
| 앱 쪽 갱신 | 앱은 한국 시간(03 NFR-31)으로 월요일 00:00이 되면 **새로고침 없이** EP-16을 다시 불러 "이번 주" 범위를 바꿉니다(목업 가정 A-28) |

---

### EP-17. `GET /v1/badges` — 뱃지 카탈로그·획득 여부 (FR-07)

뱃지 화면에 **5종 전체**(받은 것 + 아직 못 받은 것의 조건 힌트·진행도)를 보여줍니다 (03 FR-07 출력 "주의 헌터 4/10").

**응답 (200 OK)** — `items` 배열 (활성 뱃지 전체, `displayOrder` 순)

| 항목 | 자료형 | 설명 | 06 대응 |
|---|---|---|---|
| `ownedCount` / `totalCount` | integer | 받은 뱃지 수 / 전체 뱃지 수 ("2/5") | `user_badge` / `badge` 건수 |
| `items[].badgeCode` | string | 뱃지 코드 (예: `CAUTION_HUNTER`) | `badge.badge_code` |
| `items[].badgeName` | string | 뱃지 이름 (예: `주의 헌터`) | `.badge_name` |
| `items[].badgeKind` | string | 종류 코드 `START`/`HABIT`/`SKILL`/`EXPLORE` | `.badge_kind` |
| `items[].badgeKindName` | string | 종류 이름 `시작`/`습관`/`실력`/`탐험` | 06 §3.6 |
| `items[].conditionText` | string | **조건 힌트** — 아직 못 받은 뱃지의 달성 조건 (FR-07 출력) | `.condition_text` |
| `items[].iconKey` | string | 아이콘 | `.icon_key` |
| `items[].displayOrder` | integer | 정렬 순서 | `.display_order` |
| `items[].isOwned` | boolean | **내가 가졌는가** | `user_badge` 존재 여부 |
| `items[].awardedAt` | string \| null | 획득 시각 | `user_badge.awarded_at` |
| `items[].progress` | integer | 현재 달성 수치. **받은 뱃지는 `target`과 같게 고정** | 계산값 (아래 표) |
| `items[].target` | integer | 목표 수치 | `badge.condition_value` |
| `items[].progressUnit` | string | 수치 단위 `회`/`일`/`종` ("4/10회") | `condition_type`에서 결정 |

**진행도(`progress`) 계산 규칙** — 06 §3.6과 같으며, 모두 유효 배출 세션 기준입니다.

| 조건 종류 | 해당 뱃지 (목표) | `progress` | 단위 |
|---|---|---|:--:|
| `VALID_COUNT` | 첫 걸음(1) · 5번의 약속(5) | 누적 유효 배출 횟수 (목표를 넘으면 목표값) | 회 |
| `ACTIVE_DAYS` | 일주일 지킴이(5) | **오늘 포함 최근 7일**(한국 날짜) 중 유효 배출한 날 수 — 7일 **연속**이 아님 | 일 |
| `CAUTION_COUNT` | 주의 헌터(10) | "주의" 품목을 올바르게 배출한 유효 세션 수 | 회 |
| `ALL_CATEGORY` | 7종 마스터(7) | 배출해 본 서로 다른 분류 수 | 종 |

> "일주일 지킴이"의 진행도는 날이 지나면 **줄어들 수 있습니다**(7일 범위가 움직이므로). 한 번 받은 뒤에는 `isOwned: true`, `progress = target`으로 고정되고 회수되지 않습니다 (06 가정 A-D3).

---

### EP-18. `GET /v1/health` — 서버 상태 확인 (NFR-10)

**응답 (200 OK)**: `{"status":"UP","time":"2026-09-21T11:00:00Z","version":"1.0.0"}`
**응답 (503)**: `{"status":"DOWN", ...}` — 데이터베이스 연결 실패 등

---

## 3. 인증 · 권한

### 3.1 인증 방식 — 익명 기기 식별자 헤더 (가정 A-A1)

```
모든 요청에 다음 헤더 한 줄을 붙입니다.

    X-Device-Id: 7f3a1c2e-9b44-4f10-8d21-6a0e5b3c9d17

서버는 이 값으로 06 app_user 표에서 사용자를 찾고(IX-01 인덱스),
"이 요청은 이 사용자의 것"이라고 판단합니다.
비밀번호도, 로그인 화면도, 토큰 만료도 없습니다.
```

| 항목 | 내용 |
|---|---|
| 형식 | UUID v4 (36자) |
| 만드는 주체 | **기기(앱)**. 브라우저 저장소에 보관 |
| 서버 등록 | `POST /v1/devices`(EP-01)에서 한 번 |
| 유효기간 | 없음. 단 06 `app_user.last_seen_at` 기준으로 오래 안 쓴 기기는 09 문서가 정하는 기간 뒤 정리 |

### 3.2 창구별 인증 필요 여부

| 인증 | 창구 | 왜 |
|:--:|---|---|
| **불필요** | EP-01 등록 / EP-05 건물 / EP-06 분류 / EP-07 안내 / EP-08 주의 / EP-09 규정 / EP-10 묶음 / EP-11 모델 / EP-18 상태 | **모두에게 똑같은 공개 기준 데이터**입니다. 개인 정보가 없어 인증할 이유가 없고, 인증을 요구하면 앱 첫 실행이 느려집니다 |
| **필요** | EP-02·03·04 내 정보 / EP-12 기록 등록 / EP-13·14·15 기록 조회·삭제 / EP-16 랭킹 / EP-17 뱃지 | "누구의" 데이터인지 가려야 하는 창구 |

### 3.3 권한 규칙 (누가 무엇을 할 수 있나)

이 서비스에는 **역할(role)이 하나뿐**입니다 — 학생 사용자. 관리자 화면을 만들지 않기 때문입니다 (02 기획서 N-7).

| 규칙 | 내용 | 위반 시 |
|---|---|---|
| **본인 자원만** | `X-Device-Id`가 가리키는 사용자의 기록만 조회·삭제 가능 | `403 NOT_RECORD_OWNER` |
| **남의 순위는 별명만** | 랭킹에서 다른 사람에 대해 나가는 정보는 **별명·순위뿐** (NFR-22). (v1.3) 점수 숫자도 내보내지 않음 (NFR-29) | — |
| **기준 데이터는 읽기 전용** | 안내 문구·주의 품목·건물 규정을 바꾸는 창구는 **만들지 않음** (02 기획서 N-7 — 규정은 설정 파일·데이터 입력으로 처리) | 해당 창구 자체가 없음 |
| **사진 업로드 없음** | 이미지를 받는 창구 자체가 없음 (NFR-19) | 해당 창구 자체가 없음 |

### 3.4 이 인증 방식의 한계와 완화책 (솔직하게 적음)

> 비밀번호가 없다는 것은 **식별자를 알아낸 사람이 그 사람 행세를 할 수 있다**는 뜻입니다. 숨기지 않고 적습니다.

| 위험 | 실제 영향 | 완화책 (본 문서 범위) | 최종 판단 |
|---|---|---|---|
| 식별자가 남에게 알려짐 | 남의 배출 기록 조회·삭제 가능 | ① 식별자를 **주소(URL)에 절대 넣지 않고 헤더로만** 전송 ② 전 구간 HTTPS(NFR-23) ③ 서버 로그에 식별자 **앞 8자만** 기록 | 09 |
| 식별자를 마구 만들어 랭킹 조작 | 순위 왜곡 | ① 기기 등록 속도 제한(EP-01: IP당 시간당 10건·하루 30건, 전체 시간당 200건 — 09 §3.4 확정) ② FR-06 하루 적립 상한 20세션 | 09 |
| 저장된 기록이 유출됨 | 피해 범위 | 애초에 저장하는 것이 **분류코드·시각·점수뿐**. 사진·이름·학번·위치가 없어 피해 범위가 근본적으로 작음 | — |
| 기기 분실·교체 | 기록·레벨·뱃지 승계 불가 | 06 `device_binding_code` 칸만 마련. **구현은 Backlog** | 09 |

| 전송 구간 보호 (NFR-23) | 내용 |
|---|---|
| 프로토콜 | HTTPS만 허용. HTTP 요청은 HTTPS로 되돌림 |
| 식별자 위치 | **헤더 전용.** 쿼리 파라미터·경로에 넣는 것을 금지 (주소는 로그·브라우저 기록에 남기 때문) |
| 응답 캐시 | 인증이 필요한 창구의 응답에는 `Cache-Control: no-store` |
| 호출 출처 제한(CORS) | 우리 웹앱 도메인만 허용 |

---

## 4. 에러코드

### 4.1 모든 에러의 공통 형식

어느 창구에서 오류가 나도 **똑같은 모양**으로 돌려줍니다. 앱은 오류 처리 코드를 한 벌만 만들면 됩니다 (가정 A-A6).

```json
{
  "error": {
    "code": "RECORD_NOT_FOUND",
    "message": "요청하신 배출 기록을 찾을 수 없어요.",
    "requestId": "req_8f2a1c",
    "details": [
      { "field": "recordId", "reason": "존재하지 않거나 이미 삭제된 번호입니다" }
    ]
  }
}
```

| 항목 | 설명 |
|---|---|
| `code` | 기계가 판단하는 **영문 대문자 코드**. 화면 분기의 기준 |
| `message` | **사용자에게 그대로 보여줄 수 있는 한국어 문구.** 기술 용어·내부 정보를 담지 않음 |
| `requestId` | 추적 번호. 오류 문의 시 이 값으로 서버 로그를 찾음 |
| `details` | 어느 항목이 왜 틀렸는지 (선택) |

### 4.2 에러코드 표

> 03 기능명세서 2장 각 FR의 **예외 목록을 코드로 옮긴 것**입니다 (03 §4.3에서 07로 넘긴 과제).

| HTTP | code | 사용자에게 보일 문구 | 언제 | 근거 FR |
|:--:|---|---|---|:--:|
| 400 | `INVALID_REQUEST` | 요청 형식이 올바르지 않아요. | JSON이 깨짐, 필수 항목 누락 | 공통 |
| 400 | `INVALID_CATEGORY_CODE` | 알 수 없는 분류입니다. | `categoryCode`가 C1~C7이 아님 | FR-02 |
| 400 | `INVALID_WEEK_KEY` | 조회할 주 형식이 올바르지 않아요. | `weekKey`가 `YYYY-Www` 형식 아님 | FR-07 |
| 400 | `INVALID_DATE_RANGE` | 시작일이 종료일보다 늦어요. | `from > to` | FR-09 |
| 401 | `DEVICE_ID_REQUIRED` | 앱을 다시 시작해 주세요. | `X-Device-Id` 헤더 없음 | 가정 A-A1 |
| 401 | `DEVICE_ID_MALFORMED` | 앱을 다시 시작해 주세요. | UUID 형식이 아님 | 가정 A-A1 |
| 401 | `DEVICE_NOT_REGISTERED` | 기기 등록이 필요해요. | 등록되지 않은 식별자 → 앱이 EP-01을 부른 뒤 재시도 | 가정 A-A1 |
| 403 | `NOT_RECORD_OWNER` | 이 기록에 접근할 수 없어요. | 남의 기록을 조회·삭제 시도 | FR-09 |
| 403 | `DEVICE_DELETED` | 삭제된 기기예요. 다시 시작해 주세요. | `app_user.deleted_at`이 설정된 사용자 | EP-04 |
| 404 | `RECORD_NOT_FOUND` | 요청하신 배출 기록을 찾을 수 없어요. | 없거나 이미 삭제된 `recordId` | FR-09 |
| 404 | `BUILDING_NOT_FOUND` | 선택한 건물을 찾을 수 없어요. | 없는 `buildingCode` | FR-08 |
| 404 | `GUIDE_NOT_FOUND` | 안내 문구를 준비 중이에요. | 해당 분류에 문구 미등록 → 앱은 **공통 기본 문구**로 대체 | FR-03 예외 |
| 404 | `MODEL_NOT_AVAILABLE` | 분류 기능을 준비하는 중이에요. 잠시 후 다시 시도해 주세요. | 배포된 모델이 없음 | FR-02 예외 |
| 409 | `SESSION_CONFLICT` | 같은 배출을 다시 저장할 수 없어요. | 같은 `clientSessionId`인데 내용이 다름 | FR-06 |
| 409 | `NICKNAME_CONFLICT` | 별명을 만드는 데 실패했어요. 다시 시도해 주세요. | 자동 생성 별명이 우연히 중복 (서버가 재시도) | 06 A-D2 |
| 413 | `PAYLOAD_TOO_LARGE` | 보낸 내용이 너무 커요. | 본문 64KB 초과 | 공통 |
| 422 | `VALIDATION_FAILED` | 입력값을 확인해 주세요. | 값 범위 위반 (예: 신뢰도 150) | 공통 |
| 429 | `TOO_MANY_REQUESTS` | 잠시 후 다시 시도해 주세요. | 속도 제한 초과 (§3.4) | 보안 |
| 500 | `INTERNAL_ERROR` | 문제가 생겼어요. 잠시 후 다시 시도해 주세요. | 서버 내부 오류 | 공통 |
| 503 | `SERVICE_UNAVAILABLE` | 서버 점검 중이에요. 판정과 안내는 계속 쓸 수 있어요. | 서버·DB 중단 | NFR-11 |

### 4.3 "에러가 아닌 것" — 헷갈리기 쉬운 3가지

| 상황 | ❌ 에러로 처리하지 않음 | ✅ 실제 처리 | 왜 |
|---|---|---|---|
| **하루 적립 상한 초과** (FR-06 예외) | `429`가 아님 | **`201` 성공** + `countedForLevel: false`, `dailyCapReached: true`, `levelUp: false` | 기록은 정상 저장돼야 합니다. 레벨 횟수에만 들어가지 않습니다 ("오늘 레벨 반영은 여기까지예요") |
| **중복 요청** (버튼 연타, FR-06 예외) | `409`가 아님 | **`200` 성공** + `duplicated: true`, **처음과 같은 레벨업·새 뱃지 결과** (다시 지급하지 않음) | 사용자 입장에선 실패가 아니라 "이미 됐음"입니다 |
| **랭킹 참여자 5명 미만** (FR-07 예외) | `404`가 아님 | **`200` 성공** + `isRankingHidden: true`, `me`만 채움(이번 주 내 배출 횟수) | 데이터가 없는 게 아니라 **일부러 안 보여주는** 것입니다 |

> 이 구분이 중요한 이유 — 에러로 처리하면 앱이 "빨간 오류 화면"을 띄웁니다. 실제로는 정상 동작인데 사용자가 고장으로 오해합니다.

### 4.4 서버가 죽었을 때 앱이 할 일 (NFR-11)

| 창구 | 서버 장애 시 앱 동작 |
|---|---|
| EP-06~11 (기준 데이터) | **기기에 보관해 둔 직전 묶음**을 사용. 화면에 기준일 표시 (FR-08 예외 "내려받기 실패") |
| EP-12 (기록 등록) | **적립 대기 건으로 기기에 저장**했다가 연결되면 자동 전송. `clientSessionId` 덕분에 여러 번 보내도 안전 (FR-06 예외 "네트워크 끊김"). 레벨·뱃지는 서버가 받은 뒤 확정되며, 그동안 앱은 "레벨 반영이 지연되고 있어요"를 표시 |
| EP-13~17 (조회·랭킹) | "기록을 불러오지 못했어요" + [다시 시도] 버튼 (FR-09 예외) |
| **FR-01~FR-05 (촬영·판정·안내)** | **아무 영향 없이 정상 동작** — 서버를 쓰지 않기 때문 (NFR-09·NFR-11) |

---

## 5. 호출 예시

> 실제로 주고받는 모습입니다. 헤더는 핵심만 적었습니다.
> 예시에 나오는 건물 코드: `DORM-A` = 진리관, `DORM-B` = 웅지관 (전체 5곳 코드표는 06 T-11·EP-05 예시).

### 예시 1 — 앱 첫 실행: 기기 등록 (EP-01)

**요청**
```http
POST /v1/devices HTTP/1.1
Host: api.example.ac.kr
Content-Type: application/json; charset=utf-8

{
  "deviceUuid": "7f3a1c2e-9b44-4f10-8d21-6a0e5b3c9d17",
  "buildingCode": "DORM-A"
}
```

**응답**
```http
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8

{
  "deviceUuid": "7f3a1c2e-9b44-4f10-8d21-6a0e5b3c9d17",
  "nickname": "초록다람쥐37",
  "buildingCode": "DORM-A",
  "levelProgress": {
    "levelCode": "LV1", "levelNumber": 1, "levelName": "새싹",
    "validDisposalCount": 0,
    "nextLevelCode": "LV2", "nextLevelName": "풀잎",
    "remainingToNextLevel": 5,
    "isMaxLevel": false
  },
  "createdAt": "2026-09-21T10:00:00Z",
  "isNew": true
}
```

---

### 예시 2 — 앱 시작: 기준 데이터 한 번에 받기 (EP-10)

**요청**
```http
GET /v1/bundle?buildingCode=DORM-A HTTP/1.1
Host: api.example.ac.kr
If-None-Match: "bundle-v7-DORM-A"
```

**응답 (바뀐 게 있을 때)**
```http
HTTP/1.1 200 OK
ETag: "bundle-v8-DORM-A"
Content-Type: application/json; charset=utf-8

{
  "bundleVersion": "bundle-v8-DORM-A",
  "generatedAt": "2026-09-21T09:00:00Z",
  "categories": [
    { "categoryCode": "C1", "categoryName": "종이",   "iconKey": "icon-paper",   "colorHex": "#2F5FA8", "displayOrder": 1 },
    { "categoryCode": "C2", "categoryName": "플라스틱", "iconKey": "icon-plastic", "colorHex": "#1F7A4D", "displayOrder": 2 }
  ],
  "guides": [
    {
      "categoryCode": "C2",
      "headline": "내용물을 비우고 물로 헹군 뒤 배출하세요",
      "steps": [
        { "order": 1, "text": "내용물을 비우세요" },
        { "order": 2, "text": "물로 한 번 헹구세요" },
        { "order": 3, "text": "라벨을 떼어내세요" },
        { "order": 4, "text": "눌러서 부피를 줄이세요" }
      ],
      "reasonText": "음식물이 남아 있으면 재활용 공정에서 걸러져 결국 소각됩니다.",
      "sourceLabel": "전국 공통 기준",
      "revision": 3
    }
  ],
  "cautions": [
    {
      "cautionId": 4,
      "itemName": "영수증",
      "misunderstoodAsCode": "C1",
      "actualCategoryCode": "C7",
      "cautionLevel": "CAUTION",
      "misconceptionText": "종이처럼 보이지만 영수증은 감열지예요",
      "reasonText": "열로 글자를 내는 특수 종이라 재활용 공정에서 걸러집니다.",
      "safetyText": null,
      "askBackText": "혹시 영수증·코팅지인가요?"
    }
  ],
  "rules": {
    "buildingCode": "DORM-A",
    "buildingName": "진리관",
    "hasCustomRule": true,
    "items": [
      {
        "ruleId": 12,
        "categoryCode": "C3",
        "overrideText": "비닐은 3층 별도 수거함에 넣어 주세요",
        "sourceLabel": "진리관 2026-09 기준",
        "effectiveFrom": "2026-09-01"
      }
    ]
  },
  "disclaimer": "AI 판정은 참고이며 최종 판단은 사용자입니다"
}
```
> (v1.7) v1.5에서 이 예시에 넣었던 `collectionSchedule`은 2026-10-09 폐기로 뺐습니다.

**응답 (안 바뀌었을 때)**
```http
HTTP/1.1 304 Not Modified
ETag: "bundle-v7-DORM-A"
```
> 본문이 아예 없습니다. 데이터도 시간도 아낍니다 (NFR-08).

---

### 예시 3 — 배출 완료: 기록 등록 + 레벨 진행 (EP-12) ★가장 중요

플라스틱 용기를 찍어 신뢰도 72%(MEDIUM)로 판정받고 [배출 완료]를 누른 상황입니다. 이번이 **14번째 유효 배출**입니다 (직전까지 누적 13번, Lv.2 풀잎).

**요청**
```http
POST /v1/records HTTP/1.1
Host: api.example.ac.kr
Content-Type: application/json; charset=utf-8
X-Device-Id: 7f3a1c2e-9b44-4f10-8d21-6a0e5b3c9d17
Idempotency-Key: c1b0f6d2-3e77-4a91-b0aa-2d5e8c7f1a03

{
  "clientSessionId": "c1b0f6d2-3e77-4a91-b0aa-2d5e8c7f1a03",
  "categoryCode": "C2",
  "confidencePct": 72,
  "confidenceBand": "MEDIUM",
  "secondCategoryCode": "C3",
  "secondConfidencePct": 24,
  "decisionSource": "AI",
  "retakeCount": 1,
  "cautionId": null,
  "cautionLevel": "NONE",
  "buildingCode": "DORM-A",
  "appliedRuleId": null,
  "guideRevision": 3,
  "inferenceMs": 640,
  "disposedAt": "2026-09-21T11:02:10Z"
}
```

**응답**
```http
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8

{
  "recordId": 58213,
  "duplicated": false,
  "countedForLevel": true,
  "dailyCapReached": false,
  "dailyRemaining": 17,
  "levelProgress": {
    "levelCode": "LV2", "levelNumber": 2, "levelName": "풀잎",
    "validDisposalCount": 14,
    "nextLevelCode": "LV3", "nextLevelName": "나무",
    "remainingToNextLevel": 1,
    "isMaxLevel": false
  },
  "levelUp": false,
  "reachedLevel": null,
  "newBadges": []
}
```
> 앱은 홈에 "Lv.2 풀잎 · 다음 레벨까지 1번"을 보여줍니다. 점수 숫자는 응답에 없습니다 (NFR-29).

**같은 요청을 한 번 더 보냈을 때 (버튼 연타)**
```http
HTTP/1.1 200 OK

{
  "recordId": 58213,
  "duplicated": true,
  "countedForLevel": true,
  "dailyCapReached": false,
  "dailyRemaining": 17,
  "levelProgress": {
    "levelCode": "LV2", "levelNumber": 2, "levelName": "풀잎",
    "validDisposalCount": 14,
    "nextLevelCode": "LV3", "nextLevelName": "나무",
    "remainingToNextLevel": 1,
    "isMaxLevel": false
  },
  "levelUp": false,
  "reachedLevel": null,
  "newBadges": []
}
```
> `validDisposalCount`가 **14 그대로**입니다. 레벨 횟수가 두 번 쌓이지 않았고, `duplicated`만 빼면 처음 응답과 똑같습니다 (FR-06 완료 판단 기준 ①, NFR-30).

---

### 예시 4 — "주의" 품목(영수증) 배출로 레벨업 + 새 뱃지 (EP-12)

예시 3 바로 다음 배출입니다. 영수증을 찍어 "주의" 판정을 받고 올바르게 일반쓰레기로 배출했습니다. 이번이 **15번째 유효 배출**이자 **10번째 "주의" 품목 배출**입니다.

**요청 본문 (일부)**
```json
{
  "clientSessionId": "a44e19c8-77b2-4c30-9f18-5b2c6e0d9a71",
  "categoryCode": "C7",
  "confidencePct": 88,
  "confidenceBand": "HIGH",
  "decisionSource": "AI",
  "retakeCount": 0,
  "cautionId": 4,
  "cautionLevel": "CAUTION",
  "buildingCode": "DORM-A",
  "disposedAt": "2026-09-21T11:04:02Z"
}
```

**응답 (201 Created)**
```json
{
  "recordId": 58214,
  "duplicated": false,
  "countedForLevel": true,
  "dailyCapReached": false,
  "dailyRemaining": 16,
  "levelProgress": {
    "levelCode": "LV3", "levelNumber": 3, "levelName": "나무",
    "validDisposalCount": 15,
    "nextLevelCode": "LV4", "nextLevelName": "숲",
    "remainingToNextLevel": 15,
    "isMaxLevel": false
  },
  "levelUp": true,
  "reachedLevel": { "levelCode": "LV3", "levelName": "나무" },
  "newBadges": [
    { "badgeCode": "CAUTION_HUNTER", "badgeName": "주의 헌터", "badgeKind": "SKILL", "iconKey": "badge-caution-hunter" }
  ]
}
```
> 누적 15번 = Lv.3 경계값이라 `levelUp: true`. 같은 세션에서 "주의 헌터"도 받아, 앱은 **바텀시트 1장**에 "Lv.3 나무가 되었어요!"와 "새 뱃지: 주의 헌터"를 함께 보여줍니다 (FR-06·FR-07). 서버 안에서는 기본 10점 + "주의" 가산 5점이 적립되지만 응답에는 나오지 않습니다 (NFR-29).

---

### 예시 5 — 하루 적립 상한 초과 (FR-06 예외 → 에러 아님)

```json
{
  "recordId": 58240,
  "duplicated": false,
  "countedForLevel": false,
  "dailyCapReached": true,
  "dailyRemaining": 0,
  "levelProgress": {
    "levelCode": "LV4", "levelNumber": 4, "levelName": "숲",
    "validDisposalCount": 31,
    "nextLevelCode": "LV5", "nextLevelName": "지구 지킴이",
    "remainingToNextLevel": 19,
    "isMaxLevel": false
  },
  "levelUp": false,
  "reachedLevel": null,
  "newBadges": []
}
```
> HTTP 상태는 **`201 Created`** 입니다. 기록은 정상 저장되고, 레벨 횟수(`validDisposalCount`)에만 들어가지 않았습니다. 앱은 "오늘 레벨 반영은 여기까지예요. 기록은 계속 남아요"를 안내합니다.

---

### 예시 6 — 내 기록 목록, "주의" 품목만 (EP-13)

**요청**
```http
GET /v1/records?cautionOnly=true&limit=20 HTTP/1.1
Host: api.example.ac.kr
X-Device-Id: 7f3a1c2e-9b44-4f10-8d21-6a0e5b3c9d17
```

**응답**
```json
{
  "items": [
    {
      "recordId": 58214,
      "disposedAt": "2026-09-21T11:04:02Z",
      "categoryCode": "C7",
      "categoryName": "일반쓰레기",
      "cautionLevel": "CAUTION",
      "confidencePct": 88,
      "decisionSource": "AI",
      "countedForLevel": true,
      "reachedLevel": { "levelCode": "LV3", "levelName": "나무" },
      "newBadges": [ { "badgeCode": "CAUTION_HUNTER", "badgeName": "주의 헌터" } ]
    }
  ],
  "nextCursor": null,
  "hasMore": false,
  "summary": {
    "monthlyCount": 23,
    "topCategoryCode": "C2",
    "byCategory": [
      { "categoryCode": "C2", "count": 11, "ratio": 0.48 },
      { "categoryCode": "C7", "count": 6,  "ratio": 0.26 }
    ]
  }
}
```

---

### 예시 7 — 주간 랭킹 (EP-16)

**요청**
```http
GET /v1/rankings/weekly?buildingCode=DORM-A&limit=10 HTTP/1.1
X-Device-Id: 7f3a1c2e-9b44-4f10-8d21-6a0e5b3c9d17
```

**응답**
```json
{
  "weekKey": "2026-W39",
  "weekStart": "2026-09-21",
  "weekEnd": "2026-09-27",
  "buildingCode": "DORM-A",
  "buildingName": "진리관",
  "scope": "BUILDING",
  "participantCount": 27,
  "isRankingHidden": false,
  "aggregatedAt": "2026-09-24T19:15:00Z",
  "top": [
    { "rankNo": 1, "nickname": "노란참새12", "isMe": false },
    { "rankNo": 2, "nickname": "파란고래08", "isMe": false }
  ],
  "me": {
    "rankNo": 12,
    "weeklyDisposalCount": 9,
    "lastWeekRankNo": 18,
    "rankDelta": 6
  }
}
```
> 다른 사람에 대해 나가는 정보는 **별명·순위뿐**입니다. 실명·학번·기기 식별자는 응답에 없습니다 (NFR-22). (v1.3) 점수 숫자는 나와 남 모두 응답에 담지 않습니다 (NFR-29).

**참여자가 5명 미만일 때 (FR-07 예외)**
```json
{
  "weekKey": "2026-W39",
  "buildingCode": "DORM-B",
  "buildingName": "웅지관",
  "scope": "BUILDING",
  "participantCount": 2,
  "isRankingHidden": true,
  "aggregatedAt": "2026-09-24T19:15:00Z",
  "top": [],
  "me": { "rankNo": null, "weeklyDisposalCount": 4, "lastWeekRankNo": null, "rankDelta": null }
}
```
> 순위표 대신 **"이번 주 내 배출 4번"** 을 보여줍니다 (03 FR-07 예외 — 5명 미만이면 순위 대신 내 배출 횟수).

---

### 예시 8 — 에러: 남의 기록 삭제 시도 (EP-15)

**요청**
```http
DELETE /v1/records/99999 HTTP/1.1
X-Device-Id: 7f3a1c2e-9b44-4f10-8d21-6a0e5b3c9d17
```

**응답**
```http
HTTP/1.1 403 Forbidden
Content-Type: application/json; charset=utf-8

{
  "error": {
    "code": "NOT_RECORD_OWNER",
    "message": "이 기록에 접근할 수 없어요.",
    "requestId": "req_8f2a1c"
  }
}
```

---

### 예시 9 — 에러: 헤더 누락 (EP-13)

```http
HTTP/1.1 401 Unauthorized

{
  "error": {
    "code": "DEVICE_ID_REQUIRED",
    "message": "앱을 다시 시작해 주세요.",
    "requestId": "req_1d0b7e"
  }
}
```
> 앱은 이 코드를 보면 `POST /v1/devices`(EP-01)를 다시 부른 뒤 원래 요청을 재시도합니다.

---

### 예시 10 — 내 정보: 최고 레벨 사용자 (EP-02) — v1.3 추가

```json
{
  "nickname": "초록다람쥐37",
  "buildingCode": "DORM-A",
  "buildingName": "진리관",
  "levelProgress": {
    "levelCode": "LV5", "levelNumber": 5, "levelName": "지구 지킴이",
    "validDisposalCount": 63,
    "nextLevelCode": null, "nextLevelName": null,
    "remainingToNextLevel": null,
    "isMaxLevel": true
  },
  "badgeCount": 4,
  "badgeTotal": 5,
  "nextBadge": {
    "badgeCode": "CATEGORY_MASTER", "badgeName": "7종 마스터",
    "conditionText": "7가지 분류를 한 번씩 모두 배출하면 받아요",
    "progress": 6, "target": 7
  },
  "totalRecords": 71
}
```
> `isMaxLevel: true`이므로 앱은 "다음 레벨까지 N번" 대신 **"최고 레벨이에요"** 를 보여줍니다. 누적 횟수·기록·뱃지·랭킹 집계는 계속됩니다 (03 FR-06 예외).

---

### 예시 11 — 뱃지 카탈로그 (EP-17) — v1.3 추가

```json
{
  "ownedCount": 2,
  "totalCount": 5,
  "items": [
    { "badgeCode": "FIRST_STEP", "badgeName": "첫 걸음", "badgeKind": "START", "badgeKindName": "시작",
      "conditionText": "첫 배출을 완료하면 받아요", "iconKey": "badge-first-step", "displayOrder": 1,
      "isOwned": true, "awardedAt": "2026-09-15T08:10:00Z", "progress": 1, "target": 1, "progressUnit": "회" },
    { "badgeCode": "PROMISE_5", "badgeName": "5번의 약속", "badgeKind": "START", "badgeKindName": "시작",
      "conditionText": "배출을 5번 완료하면 받아요", "iconKey": "badge-promise-5", "displayOrder": 2,
      "isOwned": true, "awardedAt": "2026-09-17T12:30:00Z", "progress": 5, "target": 5, "progressUnit": "회" },
    { "badgeCode": "WEEK_KEEPER", "badgeName": "일주일 지킴이", "badgeKind": "HABIT", "badgeKindName": "습관",
      "conditionText": "최근 7일 중 5일 이상 배출하면 받아요", "iconKey": "badge-week-keeper", "displayOrder": 3,
      "isOwned": false, "awardedAt": null, "progress": 3, "target": 5, "progressUnit": "일" },
    { "badgeCode": "CAUTION_HUNTER", "badgeName": "주의 헌터", "badgeKind": "SKILL", "badgeKindName": "실력",
      "conditionText": "\"주의\" 품목을 10번 올바르게 배출하면 받아요", "iconKey": "badge-caution-hunter", "displayOrder": 4,
      "isOwned": false, "awardedAt": null, "progress": 4, "target": 10, "progressUnit": "회" },
    { "badgeCode": "CATEGORY_MASTER", "badgeName": "7종 마스터", "badgeKind": "EXPLORE", "badgeKindName": "탐험",
      "conditionText": "7가지 분류를 한 번씩 모두 배출하면 받아요", "iconKey": "badge-category-master", "displayOrder": 5,
      "isOwned": false, "awardedAt": null, "progress": 5, "target": 7, "progressUnit": "종" }
  ]
}
```
> 못 받은 뱃지도 **조건 힌트와 진행도**("주의 헌터 4/10회")를 함께 보여줍니다 (03 FR-07 출력). "일주일 지킴이"는 최근 7일 중 3일 배출한 상태입니다.

---

### 예시 12 — ~~건물 규정 + 수거 규칙 7줄 전체 (EP-09)~~ — 폐기 (2026-10-09)

> **폐기 (2026-10-09)** — `collectionSchedule` 폐기로 이 예시도 거둡니다. 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음. 번호 "예시 12"는 다시 쓰지 않습니다. 건물 규정만 받는 EP-09 응답 모양은 §2 EP-09 표와 예시 2의 `rules`를 봅니다.

---

## 6. FR ↔ API 대응 점검

> 03 기능명세서 FR-01~FR-11이 **API 관점에서 빠짐없이 지원되는지** 확인하는 표입니다. (v1.7: FR-10은 2026-10-09 폐기)

| FR | 기능 | 사용하는 창구 | 지원 | 비고 |
|:--:|---|---|:--:|---|
| FR-01 | 사진 촬영·업로드 | **없음 (의도적)** | ✅ | 기기 안에서만. 이미지 업로드 창구가 없는 것이 요구사항 충족 (NFR-19) |
| FR-02 | 7종 자동 분류 | EP-11(모델 정보), EP-06(분류코드) | ✅ | 판정 자체는 기기. 서버는 모델 주소·검사값·분류 기준만 제공 |
| FR-03 | 배출 방법 안내 | EP-07 / EP-10 | ✅ | 분류명·행동 단계·이유 3덩어리 + 하단 고정 문구(`disclaimer`) |
| FR-04 | "주의" 경고·이유 | EP-08 / EP-10 | ✅ | 오해/실제/이유/안전안내/되묻기 문구 모두 응답에 포함. (v1.5) 이유 복습 카드(SCR-08 ⑤)는 같은 `reasonText` — 새 항목 없음 (A-A16) |
| FR-05 | 신뢰도·재촬영 | **없음 (기기 처리)** + EP-12 기록 | ✅ | 3구간 분기는 기기. 결과(`confidenceBand`·`decisionSource`·`retakeCount`)만 EP-12로 저장 |
| FR-06 | 배출 기록·레벨 진행 | EP-12(기록·레벨 진행), EP-02(현재 레벨), EP-01·03(`levelProgress`) | ✅ | `levelProgress` 공통 객체(현재 레벨·누적 횟수·남은 횟수·최고 레벨), 레벨업 1회성·멱등 재응답(NFR-30), 하루 상한은 성공 응답으로 표현(§4.3), 점수 비노출(NFR-29) |
| FR-07 | 주간 랭킹·뱃지 | EP-17(뱃지 카탈로그), EP-12(`newBadges`), EP-02(`nextBadge`), EP-16(랭킹·보조), EP-03(소속), EP-05(건물) | ✅ | (v1.3) 뱃지 5종 종류·조건 힌트·진행도, 새 뱃지 1회성(NFR-30). 랭킹: 내 순위 항상 포함, 5명 미만 숨김(09 T-08로 상향) 시 내 배출 횟수, 집계 시각 표시, 별명만 노출 |
| FR-08 | 기숙사 규정 | EP-09 / EP-10, EP-05(건물 목록), EP-03(소속 선택) | ✅ | 미래 시작일 규정은 서버가 걸러냄, 출처 라벨 제공 |
| FR-09 | 내 배출 기록 | EP-13(목록), EP-14(상세), EP-15(삭제), EP-04(전체 삭제) | ✅ | 20건씩·조건 걸러내기·그때 안내 다시 보기·본인만 삭제·(v1.3) 기록별 레벨업·새 뱃지 표시(점수 숫자 없음) |
| ~~FR-10~~ | ~~수거 요일·배출 시간 안내~~ — **폐기 (2026-10-09)** | — | — | 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음. `collectionSchedule` 삭제 |
| FR-11 | **(v1.6)** 기기 등록·식별·초기화 (09 SEC-05, 03 §1.3) | EP-01(등록), EP-04(전체 삭제·초기화) | ✅ | 이름·학번 없이 익명 식별자만. 기기 초기화 = EP-04 후 식별자 폐기(09 C-2) |

**FR-01~FR-09·FR-11 전부 API 관점 지원 확인 — 누락 0건(FR-10 폐기).**
(FR-01·FR-05의 "창구 없음"은 누락이 아니라 온디바이스 원칙 충족입니다.)

### 6.1 NFR 대응 점검 (API가 책임지는 항목만)

| NFR | 내용 | 본 문서에서의 반영 |
|:--:|---|---|
| NFR-07 | 서버 응답 1초 이내 (p95) | 랭킹 집계 표 사용(06 A-D6), 커서 페이지네이션, 06 인덱스 IX-04·IX-08·IX-11·IX-16(누적 횟수 1건 읽기) |
| NFR-08 | 첫 실행 30초 이내 / 모델 20MB 이하 | EP-10 묶음 1회 호출 + ETag 304, EP-11이 `fileSizeBytes` 제공 |
| NFR-09 | 오프라인에서 FR-01~05 동작 | 기준 데이터를 기기 보관, EP-12는 `disposedAt` 분리로 지연 전송 허용. (v1.5) 이유 복습 카드도 EP-10 보관본으로 오프라인 동작 |
| NFR-11 | 서버 장애 시 판정·안내 계속 | §4.4 장애 시 앱 동작 규정 |
| NFR-19 | 사진 서버 전송 0건 | 이미지 창구·이미지 항목 **0개** (§0.1) |
| NFR-21 | 이름·학번·전화·이메일 미수집 | 어느 요청·응답에도 해당 항목 **0개** |
| NFR-22 | 랭킹에 별명만 | EP-16 응답에 `nickname`만 (§5 예시 7) |
| NFR-23 | HTTPS 통신 | §3.4 전송 구간 보호 |
| NFR-24 | 판정 한계 고지 문구 | EP-07·EP-10 응답의 `disclaimer` 필드로 서버가 내려줌 |
| NFR-29 | 점수를 주된 지표로 노출 안 함 | **(v1.3)** 사용자 응답 어디에도 포인트 숫자 항목 0개 — 레벨(`levelProgress`)·뱃지로 대체 (§2 변경 대조표) |
| NFR-30 | 레벨업·뱃지 1회성 | **(v1.3)** EP-12 멱등 재응답(처음과 같은 내용, 지급은 1번) + 06 IX-16·UK(`user_id`,`badge_code`) 구조 보장 + 앱의 세션별 알림 1회 표시(가정 A-A11) |

---

## 7. 이 문서 자체 점검 (문서정의 13종 §3 기준)

| 필수 목차 | 위치 | 상태 |
|---|:--:|:--:|
| **창구(엔드포인트) 목록** | 1장 (EP-01~EP-18, 18건) | ✅ |
| **요청·응답 스키마** | 2장 (창구별 항목·자료형·필수·06 표 대응 + v1.3 공통 객체 `levelProgress`·변경 대조표. v1.5 공통 객체 `collectionSchedule`은 v1.7 폐기) | ✅ |
| **인증·권한** | 3장 (익명 기기 식별자 헤더 · 창구별 필요 여부 · 권한 규칙 · 한계와 완화책) | ✅ |
| **에러코드** | 4장 (공통 형식 + 20개 코드 + "에러가 아닌 것" 3건 + 장애 시 동작) | ✅ |
| **호출 예시** | 5장 (JSON 활성 11건 — 정상 8건·예외 1건·에러 2건. v1.3에서 레벨업·최고 레벨·뱃지 카탈로그 반영. v1.5의 예시 12(수거 규칙 7줄)는 v1.7 폐기) | ✅ |
| 메타 표 (맨 위) | 문서 상단 | ✅ |
| 변경이력 표 (맨 아래) | 문서 하단 | ✅ |

### 7.1 다음 문서로 이어지는 것

| 이 문서의 내용 | 이어받는 문서 |
|---|---|
| 가정 A-A1 (익명 기기 식별자 인증)·§3.4 한계 | **09 보안·개인정보 설계서** — 최종 확정, 보존·파기·동의 절차 |
| §4.2 에러코드 20건 | **10 테스트·QA 전략서** — 예외·오류 시나리오 시험 항목 |
| §4.3 "에러가 아닌 것" 3건 | **04 화면설계서** — 오류 화면과 정상 안내 화면 구분 |
| Base URL·도메인 (가정 A-A8) | **11 운영·배포 계획서** — 실제 주소 확정 |
| EP-01~EP-18 번호 | **01 INDEX+RTM** — 요구사항 추적표의 API 열 |

### 7.2 아직 확정되지 않은 것 (정직하게 표시)

| 항목 | 현재 | 확정 문서 | 시점 |
|---|---|:--:|:--:|
| 실제 서버 도메인 (가정 A-A8) | 미정 (무료 호스팅 선택 전) | 11 운영·배포 | 6주차 |
| 하루 적립 상한 20세션 | 임시안 (03 §6.1) | 03 v1.1 | 7주차 |
| 포인트 10점/+5점 (서버 내부 계산용) | 임시안 (03 §6.1) | 03 v1.1 | 7주차 |
| 레벨 필요 누적 횟수 5/15/30/50번 | 임시안 (03 3.8절) — 정식 운영 전 1번만 바꾸는 것이 원칙 (06 §3.8) | 03 | 7주차 |
| `disposedAt` 허용 범위 (미래 시각·너무 오래된 시각 거부 기준) | 미정 — 기기 시각 조작으로 "일주일 지킴이"·하루 상한을 악용하는 것 대비 (06 가정 A-D11) | 09 보안·개인정보 | 6주차 전 |
| 신뢰도 경계 60%/80% | 임시안 (03 §6.1) | 03 v1.1 | 4주차 말 |
| 기기 이어받기(`device_binding_code`) | 06에 칸만 마련, **API 없음** | Backlog | 과제 범위 밖 |
| (v1.5) 기기 시간대가 한국이 아닐 때 | **(v1.6 확정)** 03 v1.5 NFR-31·목업 v1.8대로 기기 설정과 상관없이 **한국 시간(Asia/Seoul)으로 환산해 계산**(기록 날짜·주간 경계, v1.7 수거 요일 계산은 폐기) | 03 | 확정 2026-10-07 |
| (v1.5) 기기 등록 FR 번호 | **(v1.6 확정) FR-11 기기 등록·식별·초기화**(03 v1.5) — EP-01 근거를 FR-11로 | 03 | 확정 2026-10-07 |

> **역정합(01 INDEX+RTM GAP-11·GAP-12 반영)** — 아래 두 항목은 더 이상 "미확정"이 아닙니다.
> - **인증 방식(A-A1)**: 익명 기기 식별자 헤더 방식으로 **확정**됨(09 §5.4 조건부 승인, 08 ADR-002).
> - **속도 제한 구체 수치**: 09 §3.4에서 **확정**됨 — EP-01 IP당 시간당 10건·하루 30건(전체 시간당 200건) / EP-12 기기당 분당 10건·하루 100건 / 삭제 계열 분당 5건 / 조회 계열 분당 60건. 이 문서 §3.4의 참조도 확정값으로 갱신했습니다(line 632).

---

## 변경이력

| 일자 | 버전 | 변경 내용 |
|------|------|----------|
| 2026-09-21 | v1.0 | 신규 작성 — 06 데이터모델(T-01~T-14)을 근거로 엔드포인트 18건(EP-01~EP-18) 확정. 03 기능명세서 개략 목록 API-01~API-10을 전부 반영하고 FR 예외·NFR 충족에 필요한 8건을 추가(사유 §1.3 명시). 창구별 요청·응답 항목을 06 DB 칸과 1:1 대응시켜 작성. 인증은 **익명 기기 식별자 헤더 `X-Device-Id`(가정 A-A1)** 로 설계하고 한계·완화책을 §3.4에 정직하게 기재. 에러코드 20건 + "에러가 아닌 것" 3건(하루 상한·중복 요청·랭킹 숨김) 구분. JSON 호출 예시 9건. **이미지 업로드 창구 0개**임을 §0.1에서 온디바이스 원칙(NFR-19)의 의도적 설계로 명시. FR-01~FR-09 API 지원 점검 누락 0건. |
| 2026-09-23 | v1.1 | **역정합(09 보안·개인정보 T-08 반영)** — 소수 인원 랭킹에서 별명·사람이 역추적될 수 있다는 09 문서 지적에 따라, `isRankingHidden` 기준을 **참여자 3명 미만 → 5명 미만**으로 상향(EP-16 및 관련 예시·매핑표 전체 반영). |
| 2026-09-28 | v1.2 | **역정합(01 INDEX+RTM GAP-11·GAP-12 반영)** — §3.4·§7.2의 속도 제한 수치를 "초안"에서 09 §3.4 확정값(EP-01·EP-12·삭제·조회 계열)으로 교체. §7.2 "아직 확정되지 않은 것" 표에서 인증 방식(A-A1)·속도 제한 항목을 제거하고, 09·08에서 이미 확정됐음을 명시. |
| 2026-10-03 | v1.3 | **기능 개편(성취 중심 레벨·뱃지)** — 역정합이 아니라 기능 개편(근거: 03 기능명세서 v1.2 3.8절·FR-06·FR-07·NFR-29·NFR-30, 06 데이터모델 v1.4). **엔드포인트 번호(EP-01~EP-18) 유지, 새 창구 없음, 새 에러코드 없음, 요청 항목 변경 없음.** **메타·용어** 갱신(레벨/뱃지·유효 배출 세션·바텀시트) / **§0.1·0.2** 역할·한계 문구 정합 / **§0.4 신설** 응답 원칙 A-A9~A-A12(점수 비노출·`levelProgress` 공통 객체·레벨업/새 뱃지 1회성과 앱 알림 1회·새 창구 없음) / **§1** EP-02·12·16·17 설명, API-08 사유, 새 창구 불필요 근거 / **§2** 공통 객체 `levelProgress`(현재 레벨 코드·이름, 누적 횟수, 다음 레벨까지 남은 횟수, 최고 레벨 여부) 신설과 v1.2→v1.3 응답 항목 변경 대조표 / **EP-01·02** 점수 항목을 `levelProgress`·뱃지 요약으로 교체 / **EP-12** 응답을 `countedForLevel`·`levelProgress`·`levelUp`·`reachedLevel`·`newBadges`로 교체, 멱등 재응답 규칙(처음과 같은 내용, 지급 1회)과 복원 근거 명시 / **EP-13·14** 점수 대신 기록별 레벨업·새 뱃지 / **EP-15** `pointsRevoked`→`achievementsRevoked` / **EP-16** 보조 기능 명시, 점수 숫자 제거, 5명 미만 시 `me.weeklyDisposalCount`(내 배출 횟수) / **EP-17** 뱃지 5종 카탈로그(종류·조건 힌트·진행도·단위) / **§3.3·3.4·4.3·4.4** 문구 정합 / **§5** 예시 1·3·4·5·6·7 갱신, 예시 10(최고 레벨)·11(뱃지 카탈로그) 추가 / **§6·6.1** FR-06·07·09 대응, NFR-29·30 추가 / **§7·7.2** 개수·미확정 항목(레벨 횟수·`disposedAt` 허용 범위) 갱신. 랭킹 5명 기준·IP 속도 제한·인증 확정 등 기존 역정합 내용과 별명 규칙(GAP-10)은 변경하지 않음. |
| 2026-10-04 | v1.4 | **기숙사 5곳 확정(국립순천대)** — 사용자 확인 사실과 06 데이터모델 v1.5 반영. **새 엔드포인트 0개 · 새 에러코드 0개 · 요청 항목 변경 없음.** **메타** 근거 문서에 06 가정 A-D12 추가 / **용어** 쿼리 파라미터 예시를 `?buildingCode=DORM-A`(진리관)로 / **EP-05** 응답 스키마에 `items[].note`(string\|null, 표시 전용) 추가, 5개 건물 전체 응답 예시 신설(진리관·웅지관(note: "남녀 함께 쓰는 기숙사")·청운관·향림관·창조관 = DORM-A~E) / **EP-09** `sourceLabel` 예시 `OO관` → `진리관` / **§5** 건물 코드 안내 1줄, 예시 2·7·10의 `제1생활관` → `진리관`, 예시 7 숨김 사례 `제2생활관` → `웅지관`. 레벨·뱃지(`levelProgress`)·랭킹 5명 기준·속도 제한 등 기존 내용은 변경하지 않음. |
| 2026-10-07 | v1.5 | **팀 결정(2026-10-07) 반영 — FR-10 수거 요일·배출 시간 안내(근거 기획서 S-10, SCR-16) · FR-04 이유 복습 카드(SCR-08 ⑤) · 주간 경계**, 06 데이터모델 v1.6 근거. **새 엔드포인트 0개(EP-01~EP-18 유지) · 새 에러코드 0개 · 요청 항목 변경 없음 · 응답은 추가만.** **메타·용어** 수거 규칙 데이터 / **§0.1** 역할·그림에 수거 규칙, 표 수 15 / **§0.4** A-A12 보강 / **§0.5 신설** A-A13(서버는 "오늘 가능" 계산 안 함, 규칙만 — 판정은 기기 로컬 시간(03 NFR-31), 앱 설치본 D-11 + EP-10 새 판)·A-A14(캠퍼스 단위 1벌, 건물 미선택도 제공)·A-A15(`UNCONFIRMED`·`SUNSET`)·A-A16(이유 복습 카드 = EP-08 `reasonText`, 새 항목 없음)·A-A17(주 = 월 00:00 ~ 일 24:00) / **§1** EP-09·10에 FR-10, 새 창구 불필요 근거 / **§2 공통 객체 `collectionSchedule` 신설**(항목 표·앱 판정 방법·JSON), 변경 대조표에 v1.5 줄 / **EP-08** 이유 복습 카드 주석 / **EP-09** `collectionSchedule` 항목·미래 판 거르기 / **EP-10** `collectionSchedule`(건물 미지정도 포함, ETag 연동)·오프라인 문구 / **EP-16** `weekStart/weekEnd`·`participantCount` 정의, 주 경계 확인표(월요일 자정 새 주, 집계 전 응답, 새벽 배출, 5명 미만) / **§5** 예시 2에 `collectionSchedule`, **예시 12 신설**(EP-09 웅지관 + 7줄 전체 + 화요일 계산 결과) / **§6·6.1** FR-04 보강, FR-10 행, NFR-09 / **§7·7.2** 개수, 미확정 4건(음식물·고철·기기 시간대·기기 등록 FR 번호). 근거에 03 v1.4(FR-10·D-11·NFR-31) 추가. |
| 2026-10-07 | v1.6 | **번호·기준 확정 반영(근거: 03 기능명세서 v1.5, 01 GAP-01·GAP-28)** — **EP-01·API-10 근거 "(전제)" → FR-11 기기 등록·식별·초기화**, §6 FR 지원 표에 FR-11 행(EP-01 등록 · EP-04 전체 삭제) / A-A13·§2 `timeZone`·판정 표·EP-16 앱 쪽 갱신의 시각 기준 "기기 로컬 시간" → **한국 시간(Asia/Seoul, 기기 설정과 무관)** / §7.2 미확정 2건(기기 시간대·기기 등록 FR 번호) 확정 처리 / `hasCustomRule` 설명 "일반 기준이에요" → "순천시 기준이에요". 엔드포인트·에러코드·항목 변경 0개. |
| 2026-10-09 | v1.7 | **`collectionSchedule` 폐기(팀 결정 2026-10-09, 근거: 03 기능명세서 v1.6 FR-10 폐기·06 데이터모델 v1.8 T-15 폐기)** — 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음. **엔드포인트 EP-01~EP-18 변경 없음.** **메타·용어** 근거 정리, "수거 규칙 데이터" 삭제 / **§0.1** 그림의 FR-10 줄 삭제 / **§0.5** A-A13~A-A15 폐기, A-A12 정정 / **§1** EP-09·EP-10 설명·FR 열에서 수거 규칙 삭제 / **§2** 공통 객체 `collectionSchedule` 폐기, EP-09·EP-10 응답 항목 삭제, 대조표에 폐기 행 / **§5** 예시 2 JSON에서 삭제, 예시 12 폐기(활성 11건) / **§6** FR-10 폐기, NFR-09 정리 / **§7.2** 음식물·고철 미결 2건 삭제. |
