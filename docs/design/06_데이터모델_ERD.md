# 06 데이터 모델 (ERD) — 생활쓰레기 분류 AI 도우미

> **최종 구현과의 관계 (2026-11-24)** — 이 문서는 기획·설계 단계에 쓴 문서입니다. 그 뒤 대상이 **순천시민 전체**로 넓어졌고, 앱은 서버 없이 기기 안에서 동작하도록 구현했으며, AI는 직접 학습한 **MobileNetV2(시험 정확도 92.4%)**를 씁니다. 본문의 기숙사·건물·서버·랭킹 관련 내용은 설계 당시 기록이고, 요구사항별 최종 구현 상태와 측정 결과는 [`docs/00_최종_구현_대조표.md`](../00_최종_구현_대조표.md)에 있습니다.


| 항목 | 내용 |
|------|------|
| 문서 유형 | 데이터 모델(ERD) (표준 문서 13종 중 06번) |
| 버전 | v1.8 |
| 작성일 | 2026-09-21 (최종 수정 2026-10-07) |
| 작성방식 | 신규 |
| 근거 문서 | **(v1.8) 03 기능명세서 v1.6** (FR-10·D-11 폐기 2026-10-09, NFR-31 범위 조정) · **(v1.6) 03 기능명세서 v1.4** (NFR-31) · **(v1.7) 03 기능명세서 v1.5** (FR-11 기기 등록·식별·초기화 번호 확정, NFR-31 한국 시간 기준) · `docs/design/02_기획서.md` (4.1 분류 C1~C7, 4.3 "주의" 품목, 5.4 온디바이스 원칙, 7.2 개인정보 제약), `docs/design/03_기능명세서.md` (FR-01~FR-09, 5장 데이터 요약 D-1~D-10, NFR-19~NFR-24), `docs/design/_문서정의_13종.md`, **03 기능명세서 v1.2** (3.8절 레벨표, FR-06 "배출 기록·레벨 진행", FR-07 뱃지 5종, NFR-29·NFR-30) · **02 기획서 v1.3** (레벨·뱃지 기능 개편) · **(v1.6) 팀 결정 2026-10-07** (FR-04 이유 복습 카드 SCR-08 ⑤ / 주간 경계 월 00:00 ~ 일 24:00) · **(v1.8) 팀 결정 2026-10-09** (FR-10 수거 요일 안내 폐기) · `mockup/index.html` v1.7 (가정 A-20~A-28) |
| 이어지는 문서 | `07_API명세서.md` (본 문서의 표 구조를 그대로 요청·응답 항목으로 씀), `09_보안_개인정보.md` (식별자·보존·파기 확정) |

> 이 문서는 **"서버 데이터베이스에 어떤 정보를, 어떤 표(테이블)로 나눠 저장할 것인가"** 를 정하는 문서입니다.
> 03 기능명세서 5장의 개략 목록(D-1~D-10)을 실제 표 구조·자료형·관계·인덱스까지 확정합니다.
> 07 API명세서는 이 문서에서 정한 항목 이름을 그대로 가져다 쓰므로, **이 문서가 먼저**입니다.

**이 문서에서 처음 나오는 약어·용어**

| 용어 | 뜻 (쉬운 말로) |
|------|--------------|
| **ERD** (Entity-Relationship Diagram, 개체-관계도) | 어떤 정보를 어떤 표로 나눠 저장하고, 표끼리 어떻게 연결되는지 그린 그림 |
| **테이블(표)** | 같은 종류의 정보를 줄(행) 단위로 쌓아 두는 저장 단위. 엑셀 시트 한 장이라고 생각하면 됩니다 |
| **컬럼(칸)** | 표의 세로 항목. 예: "배출 시각", "분류코드" |
| **PK** (Primary Key, 기본키) | 그 표에서 한 줄을 콕 집어내는 대표 번호. 절대 중복되지 않습니다 |
| **FK** (Foreign Key, 외래키) | 다른 표의 PK를 가리키는 칸. 표와 표를 잇는 연결고리입니다 |
| **UK** (Unique Key, 고유키) | PK는 아니지만 값이 중복되면 안 되는 칸 |
| **인덱스(index)** | 책의 색인처럼, 특정 칸으로 빨리 찾을 수 있게 만들어 두는 목차. 조회가 빨라지는 대신 저장할 때 조금 느려집니다 |
| **1:N (일대다)** | "한 사람이 여러 건의 기록을 가진다"처럼 한쪽이 여러 개를 거느리는 관계 |
| **UUID** (Universally Unique IDentifier) | 전 세계에서 겹치지 않도록 만들어진 긴 임의 문자열. 예: `7f3a1c2e-...`. 이름·학번 같은 개인정보가 전혀 들어 있지 않습니다 |
| **soft delete (논리 삭제)** | 데이터를 실제로 지우지 않고 "지워진 상태"라고 표시만 해 두는 방법. 되돌릴 수 있고, 통계가 어긋나지 않습니다 |
| **timestamptz** | 시간대(타임존) 정보를 함께 담는 날짜·시각 자료형 |
| **멱등(冪等, idempotent)** | 같은 요청을 두 번 보내도 결과가 한 번 보낸 것과 똑같은 성질. 버튼 연타로 포인트·레벨 횟수가 두 번 쌓이거나 같은 뱃지가 두 번 지급되는 사고를 막습니다 |
| **파생 값(derived value)** | 따로 저장하지 않고, 이미 저장된 다른 값으로 **그때그때 계산해 내는 값**. 예: 레벨은 누적 유효 배출 횟수로 계산합니다 |
| **유효 배출 세션** | 하루 적립 상한(20세션) 안에 들어온 [배출 완료] 1건. 레벨·뱃지 횟수는 이것만 셉니다 (03 기능명세서 FR-06) |
| **NFR-29 / NFR-30** | 03 기능명세서 3.8절의 비기능 요구. NFR-29 = 포인트(점수) 숫자를 화면의 주된 지표로 쓰지 않음, NFR-30 = 같은 레벨업 알림·같은 뱃지 지급이 두 번 생기지 않음 |
| **이유 복습 카드** | (v1.6) "주의"·"위험" 품목을 [배출 완료]했을 때 배출 완료 시트(SCR-08 ⑤)에 한 장 나오는 "왜 그런지" 한 문장. 버튼 없음, 점수·레벨과 무관 (FR-04 출력) |

---

## 0. 이 문서의 대전제 (가정 — 반드시 먼저 읽을 것)

> **아래는 앞 문서(02·03)에 명시돼 있지 않아 이 문서에서 "가정"으로 두고 설계한 내용입니다.**
> 임의 결정이 아니라 **가정임을 표시**하며, 확정 권한은 09 보안·개인정보 설계서에 있습니다. 확정 결과가 다르면 본 문서를 v1.1로 고칩니다.

### 0.1 가정 A-D1 — 사용자 식별은 "익명 기기 식별자" (가장 중요)

| 항목 | 내용 |
|------|------|
| **배경** | 03 기능명세서 §1.3에서 발견된 공백 — FR-06(레벨 진행)·FR-07(뱃지·랭킹)·FR-09(기록)은 "이 기록이 누구 것인지" 구분할 수단이 필요한데, 02 기획서에는 회원가입·로그인 이야기가 전혀 없습니다 |
| **가정 내용** | **회원가입·로그인을 만들지 않습니다.** 앱을 처음 열 때 기기에서 임의의 UUID(기기 식별자)를 하나 만들어 서버에 등록하고, 이후 모든 요청에 이 값을 붙여 "같은 사람"임을 구분합니다 |
| **왜 이렇게 가정했나** | ① 02 기획서 7.2 "이름·학번·전화번호·이메일을 수집하지 않음"(NFR-21)과 충돌하지 않습니다. ② 03 기능명세서 §1.3의 **권고안과 동일**합니다. ③ 회원가입 화면·비밀번호 관리·계정 찾기를 만들 필요가 없어 8주 일정에 맞습니다 |
| **이 가정의 한계** | 기기를 바꾸거나 브라우저 저장소를 지우면 **레벨·뱃지·기록이 이어지지 않습니다.** 복구 수단이 없습니다. 반대로 한 사람이 여러 기기로 여러 계정을 만들 수도 있습니다(랭킹 악용 여지) |
| **한계에 대한 대비** | 본 모델에 `device_binding_code`(기기 이어받기용 일회성 코드) 칸을 미리 두되, **6주차 구현 범위에는 넣지 않습니다**(Backlog). 랭킹 악용은 일일 적립 상한(FR-06)으로 영향을 제한합니다 |
| **확정 주체** | **09 보안·개인정보 설계서에서 조건부 승인으로 확정됨**(조건 C-1~C-5). 이 확정을 실행할 03 기능명세서의 기기 등록·식별·초기화 기능은 **(v1.7) FR-11로 번호 확정**(03 v1.5 1.1 표, 상세는 09 확정 후 작성) — 01 INDEX+RTM GAP-01 참조 (v1.6 정정: GAP-10 → GAP-01, 01 GAP-27 지적). FR-10은 "수거 요일·배출 시간 안내"였으나 2026-10-09 폐기(번호 재사용 안 함) |

### 0.2 그 밖의 가정

| 번호 | 가정 | 왜 필요했나 | 틀렸을 때 |
|:---:|------|-----------|----------|
| A-D2 | **별명은 서버가 자동 생성**한다 (예: "초록다람쥐37"). 사용자가 직접 입력하지 않는다 | 자유 입력을 허용하면 사용자가 본인 이름·학번을 적어 넣어 개인정보가 들어올 수 있음 (NFR-21·NFR-22 위반) | 자유 입력을 허용하려면 금칙어·개인정보 검사 로직이 추가로 필요 |
| A-D3 | 사용자가 배출 기록을 지우면 **논리 삭제(soft delete)** 하고, 이미 받은 포인트는 **회수하지 않는다**. **(v1.4) 누적 유효 배출 횟수(레벨)와 받은 뱃지도 회수하지 않는다** | 포인트를 되돌리면 이미 확정된 지난 주 랭킹이 뒤늦게 바뀌어 다른 사람의 순위까지 흔들림. 레벨 횟수를 되돌리면 레벨이 내려갔다가 다시 오르면서 **같은 레벨업 알림이 또 뜸**(NFR-30 위반) | 물리 삭제·포인트 회수를 원하면 랭킹 재집계 절차가 추가로 필요 |
| A-D4 | 데이터베이스는 **PostgreSQL 호환**을 기준으로 자료형을 적는다 | 02 기획서 7.2 "무료 등급 도구만" 제약에서 무료로 쓸 수 있는 대표 선택지. 최종 선택은 08 아키텍처+ADR | MySQL·SQLite로 바뀌면 `timestamptz`→`DATETIME` 등 자료형 표기만 치환 |
| A-D5 | 모든 시각은 **UTC로 저장**하고 화면에서 한국 시간(Asia/Seoul)으로 바꿔 보여준다. 단 "주간 경계(월요일 00:00)"는 **한국 시간 기준**으로 계산한다 | FR-07이 "월요일 00:00 초기화"를 요구하는데, 기준 시간대를 정하지 않으면 집계가 9시간 어긋남 | — |
| A-D6 | 주간 랭킹은 **미리 계산해 두는 집계 표**로 만든다 (5분 주기 갱신) | 조회할 때마다 전부 합산하면 NFR-07(서버 응답 1초 이내)을 지키기 어려움. FR-07 예외의 "5분 전 기준" 표시와도 맞음 | 참여자가 적으면 실시간 합산으로 바꿔도 됨 |
| A-D7 | 캠퍼스와 건물을 **2단계**로 나눈다 (캠퍼스 1 : 건물 N) | 02 기획서 S-8이 "캠퍼스·기숙사"를 함께 말하고, N-2에서 "우리 캠퍼스 단위"로 한정했기 때문 | 캠퍼스가 하나뿐이면 캠퍼스 표는 1줄만 쓰이고 구조는 그대로 유효 |
| A-D8 | 일일 적립 상한(20세션)은 **별도 표를 만들지 않고** 포인트 이력을 날짜로 세어 판정한다 (v1.4: `valid_seq`가 있는 줄 = 유효 세션만 셈) | 표를 늘리지 않고도 같은 판정이 가능. 표가 적을수록 어긋날 여지가 적음 | 사용량이 커지면 일별 요약 표를 추가 |
| A-D9 | **(v1.4) 레벨은 저장하지 않는 파생 값**이다. 레벨표(Lv.1~Lv.5, 필요 누적 횟수 0·5·15·30·50)는 표(테이블)로 만들지 않고 **서버 설정값**으로 둔다 (§3.8) | 03 기능명세서 3.8절 레벨표가 임시안(7주차 조정)이라, 레벨을 칸에 저장하면 기준이 바뀔 때마다 모든 사용자의 저장값을 고쳐야 함. 줄이 5개뿐이고 개발팀만 바꾸므로 신뢰도 경계값(§3.2)처럼 설정값이 알맞음 | 레벨별 이미지·문구를 자주 바꿔야 하면 `level` 기준정보 표를 추가 |
| A-D10 | **(v1.4) 유효 배출 세션** = `point_ledger` 중 `point_reason`이 `DAILY_CAP`이 아닌 줄. 각 줄에 "그 사용자의 몇 번째 유효 배출인가"를 `valid_seq`로 남기고, **누적 유효 배출 횟수 = `valid_seq`의 최댓값**으로 본다 (§0.3) | 하루 상한 이내 여부가 이미 이 표에 있으므로 같은 표에서 세는 것이 가장 어긋나지 않음 | — |
| A-D11 | **(v1.4) `point_ledger.earned_date`는 그 세션 `disposed_at`(실제 배출 시각)의 한국 날짜**로 정한다. 하루 상한과 "일주일 지킴이"의 하루(한국 시간 0시~24시)를 같은 날짜로 센다 | 기존 칸 설명이 "한국 시간 기준 날짜"까지만 적혀 있어 서버 도착일인지 배출일인지 모호했음. 오프라인 지연 전송(§4.3)이어도 실제로 배출한 날로 세야 사용자 기대와 맞음 | 기기 시각을 조작해 과거 날짜로 보내는 악용은 `disposedAt` 허용 범위로 막아야 함 → 09 보안·개인정보에서 확정 (07 §7.2) |
| A-D12 | **(v1.5) 건물 표에 표시용 선택 칸 `note`(varchar(40), NULL 허용)를 둔다.** 웅지관(`DORM-B`)에만 "남녀 함께 쓰는 기숙사"를 넣고 나머지 4곳은 비워 둔다. 이 칸은 **화면 보조 안내 글자 전용**이며 순위·참여자 수·권한 판정에 쓰지 않는다 | 사용자가 "웅지관은 남학생·여학생이 함께 사는 남녀 혼용 기숙사"라고 직접 확인함 + 04 화면설계서에서 건물 선택 화면에 보조 안내 글자로 보여주자는 제안. 건물 정보는 한곳(`building`)에 모으는 원칙(§1.3)이라 별도 표 없이 칸 하나로 충분 | 다른 건물의 성별 정보가 확인되면 같은 칸에 문구만 넣으면 됨. 만약 성별을 **판정 조건**으로 써야 하는 요구가 생기면 이 칸이 아니라 별도 코드 칸을 새로 설계해야 함 |
| ~~A-D13~~ | **폐기 (2026-10-09)** — T-15 `collection_schedule`·FR-10 수거 요일 판정 전용 가정. 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음 | — | — |
| ~~A-D14~~ | **폐기 (2026-10-09)** — T-15 `collection_schedule`·FR-10 수거 요일 판정 전용 가정. 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음 | — | — |
| ~~A-D15~~ | **폐기 (2026-10-09)** — T-15 `collection_schedule`·FR-10 수거 요일 판정 전용 가정. 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음 | — | — |
| A-D16 | **(v1.6) 이유 복습 카드(FR-04, SCR-08 ⑤)는 새 표·새 칸 없이** 기존 `caution_item.reason_text`를 그대로 씁니다. 카드를 보여줬는지도 저장하지 않습니다 | 팀 결정: 이유 문장은 기존 안내 문구 재사용. 버튼·점수가 없어 남길 결과가 없음(퀴즈 폐기로 정답·오답 기록도 불필요) | 카드에 "다시 보지 않기" 같은 조작이 생기면 그때 저장 칸을 검토 |
| A-D17 | **(v1.6) 주간 횟수·랭킹의 한 주 = 한국 시간 월요일 00:00:00 ~ 일요일 24:00(= 다음 월요일 00:00 직전).** 새벽 0~3시 배출도 **그 달력 날짜**의 주에 셉니다(예: 월요일 01:00 배출 = 새 주). "참여자" = 그 주 그 건물에서 **유효 배출을 1번 이상 한 사람(나 포함)** | 팀 결정(2026-10-07). 기록 날짜(`earned_date`, 가정 A-D11)는 언제나 한국 달력 날짜 (03 NFR-31) | — |

### 0.3 (v1.4) 누적 유효 배출 횟수를 어떻게 저장할 것인가 — 세 가지 안 비교

> 03 기능명세서 5.1 주석이 "레벨을 따로 저장할지 매번 계산할지는 06에서 정한다"고 넘긴 과제입니다. **새 표는 만들지 않고**, 꼭 필요한 칸만 더하는 방향으로 세 가지 안을 비교했습니다.

| 안 | 방법 | 빠르기 (NFR-07 1초 이내) | 레벨업 중복 방지 (NFR-30) | 재전송 시 같은 응답 (07 EP-12 멱등) | 판단 |
|---|---|---|---|---|:--:|
| A. 매번 세기 | 칸 추가 없이 요청 때마다 `point_ledger` 줄 수를 셈 | 보통 — 8주간 사용자당 최대 약 1,100줄이라 감당은 가능 | **약함** — 같은 사용자의 두 세션이 동시에 들어오면 둘 다 "지금 4번"으로 읽고 둘 다 "5번째 → 레벨업"으로 판단할 수 있음 | **불가** — 나중에 다시 세면 그 사이 늘어난 횟수가 섞여 처음 응답을 복원 못 함 | ✗ |
| B. 사용자 표에 합계 칸 | `app_user`에 누적 횟수 칸(예: `valid_disposal_count`)을 두고 +1 | 가장 빠름 (칸 하나 읽기) | 보통 — 사용자 줄을 잠그면 막을 수 있으나 구조로 막지는 못함 | **불가** — 합계는 "지금 값"만 있어 그 세션 당시 값을 복원 못 함. `total_points`처럼 장부와 어긋나지 않는지 대조 검사가 하나 더 필요 | △ |
| **C. 장부 줄마다 순번** | `point_ledger`에 `valid_seq`(유효 배출 순번) 칸 1개 + (`user_id`, `valid_seq`) 고유키 | 빠름 — 고유키 인덱스(IX-16)에서 최댓값 1건만 읽음 | **강함** — 같은 사람에게 같은 순번이 두 번 생길 수 없어, 경계값(5·15·30·50번째) 레벨업이 **구조적으로 1번만** 생김 | **가능** — 그 세션의 순번이 남아 있어 당시 레벨·남은 횟수·레벨업 여부를 그대로 복원 | **✅ 채택** |

**결론** — `app_user`에는 누적 횟수·레벨 칸을 **두지 않습니다.** 03 D-1의 "누적 유효 배출 횟수·현재 레벨"은 `valid_seq`의 최댓값과 레벨표(§3.8)로 계산해 07 API 응답에 담습니다. v1.4에서 추가한 칸은 아래가 전부입니다 (**새 표 0개**).

| v1.4 추가 칸 | 왜 꼭 필요한가 |
|---|---|
| `point_ledger.valid_seq` | 위 안 C. 누적 횟수·레벨업 1회성(NFR-30)·재전송 응답 복원·FR-09 "그 배출로 생긴 레벨업" 표시 |
| `user_badge.record_id` | "어느 배출 세션 때문에 받은 뱃지인가". EP-12를 다시 보냈을 때 **처음과 같은 새 뱃지 목록**을 돌려주고(멱등), FR-09 기록 목록에 "그 배출로 받은 새 뱃지"를 보여주는 데 필요 |
| `badge.badge_kind` · `badge.condition_window_days` · `badge.display_order` | 뱃지 카탈로그(§3.6)의 **종류**(시작·습관·실력·탐험), "최근 **7일** 중 5일" 같은 기간 조건, 화면 정렬 순서. 5줄짜리 기준정보 표라 부담 없음 |

### 0.4 ~~(v1.6) 수거 요일·배출 시간을 어디에 담을 것인가~~ — 폐기 (2026-10-09)

> **폐기 (2026-10-09, 팀 결정)** — 03 FR-10·D-11 폐기로 이 절의 결론(새 표 T-15 `collection_schedule`)도 거둡니다. 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음. **T-15는 만들지 않으며** 번호는 다시 쓰지 않습니다. 이유 복습 카드(FR-04)는 그대로 기존 `caution_item.reason_text`를 씁니다(가정 A-D16).

---

## 1. ERD (개체-관계도)

### 1.1 한눈에 보는 그림 (텍스트 다이어그램)

```
  ┌──────────────── 사람·활동 영역 (사용자가 만드는 데이터) ─────────────────┐
  │                                                                          │
  │   campus (캠퍼스)                                                        │
  │      │ 1                                                                 │
  │      ▼ N                                                                 │
  │   building (기숙사 건물) ◀──── N:1 ──── app_user (익명 사용자)           │
  │      │ 1                                        │ 1                      │
  │      │                                          ├───── 1:N ─────┐        │
  │      │                                          │               │        │
  │      ▼ N                                        ▼ N             ▼ N      │
  │   building_rule (건물별 규정)            disposal_record   user_badge    │
  │      │ N                                  (배출 기록)      (보유 뱃지)   │
  │      │                                          │ 1              │ N     │
  │      ▼ 1                                        ▼ 1              ▼ 1     │
  │   waste_category (7대 분류) ◀────── N:1 ────────┘            badge      │
  │      ▲ 1        ▲ 1                             │ 1        (뱃지 마스터) │
  │      │ N        │ N                             ▼ 1                      │
  │   disposal_guide  caution_item            point_ledger                   │
  │   (배출 안내 문구) ("주의" 품목)          (포인트 이력)                  │
  │      │ 1                                                                 │
  │      ▼ N                                  weekly_ranking (주간 랭킹 집계) │
  │   guide_step (행동 단계)                   ▲ N:1 app_user, N:1 building  │
  │                                                                          │
  └──────────────────────────────────────────────────────────────────────────┘

  ┌──────── 기준정보 영역 (개발팀이 넣는 데이터) ────────┐
  │  waste_category · disposal_guide · guide_step        │
  │  caution_item · campus · building · building_rule    │
  │  badge · ai_model_release                            │
  └──────────────────────────────────────────────────────┘

  ※ 사진(이미지)을 담는 표는 이 그림 어디에도 없습니다 — 의도된 설계입니다 (§5.2).
  ※ (v1.4) 레벨은 표가 아니라 point_ledger.valid_seq로 계산하는 파생 값이라 그림에 따로 없습니다 (§0.3·§3.8).
  ※ (v1.4) point_ledger(포인트 이력)는 서버 내부 계산용입니다 — 화면의 주된 지표 아님 (NFR-29).
  ※ (v1.8) T-15 collection_schedule(수거 요일)은 2026-10-09 폐기 — 표를 만들지 않습니다 (§0.4).
  ※ (v1.6) 이유 복습 카드(SCR-08 ⑤)는 caution_item.reason_text를 그대로 씁니다 — 새 표·칸 없음 (가정 A-D16).
```

### 1.2 Mermaid ERD (도구로 그림을 그릴 때)

```mermaid
erDiagram
    CAMPUS ||--o{ BUILDING : "캠퍼스에 건물이 여럿"
    BUILDING ||--o{ BUILDING_RULE : "건물마다 규정 여럿"
    BUILDING ||--o{ APP_USER : "건물에 사용자 여럿(선택)"
    BUILDING ||--o{ WEEKLY_RANKING : "건물별 주간 순위"

    WASTE_CATEGORY ||--o{ DISPOSAL_GUIDE : "분류마다 기본 안내 1건"
    WASTE_CATEGORY ||--o{ CAUTION_ITEM : "분류별 주의 품목"
    WASTE_CATEGORY ||--o{ BUILDING_RULE : "분류별 규정 덮어쓰기"
    WASTE_CATEGORY ||--o{ DISPOSAL_RECORD : "기록의 최종 분류"
    DISPOSAL_GUIDE ||--o{ GUIDE_STEP : "안내마다 행동 단계 여럿"

    APP_USER ||--o{ DISPOSAL_RECORD : "사용자의 배출 기록"
    APP_USER ||--o{ POINT_LEDGER : "사용자의 포인트 이력"
    APP_USER ||--o{ USER_BADGE : "사용자가 획득한 뱃지"
    APP_USER ||--o{ WEEKLY_RANKING : "사용자의 주간 집계"
    BADGE ||--o{ USER_BADGE : "뱃지 종류"
    DISPOSAL_RECORD ||--o| POINT_LEDGER : "기록 1건당 적립 최대 1건"
    DISPOSAL_RECORD ||--o{ USER_BADGE : "이 세션으로 받은 뱃지(v1.4)"
    CAUTION_ITEM ||--o{ DISPOSAL_RECORD : "주의 품목 판정 결과(선택)"

    CAMPUS {
        smallint campus_id PK
        varchar  campus_code UK
        varchar  campus_name
    }
    BUILDING {
        int      building_id PK
        smallint campus_id FK
        varchar  building_code UK
        varchar  building_name
        varchar  note "표시용 보조 안내, NULL 허용(v1.5)"
        boolean  is_active
    }
    APP_USER {
        bigint      user_id PK
        uuid        device_uuid UK "익명 기기 식별자"
        varchar     nickname "자동 생성 별명"
        int         building_id FK "NULL 허용"
        int         total_points "내부 계산용(NFR-29)"
        timestamptz created_at
        timestamptz last_seen_at
        timestamptz deleted_at "NULL이면 사용 중"
    }
    WASTE_CATEGORY {
        char     category_code PK "C1~C7"
        varchar  category_name
        varchar  icon_key
        char     color_hex
        smallint display_order
    }
    DISPOSAL_GUIDE {
        int      guide_id PK
        char     category_code FK
        varchar  headline
        text     reason_text
        varchar  source_label
        int      revision
    }
    GUIDE_STEP {
        int      step_id PK
        int      guide_id FK
        smallint step_order
        varchar  step_text
    }
    CAUTION_ITEM {
        int      caution_id PK
        varchar  item_name
        char     misunderstood_as_code FK "사람들이 착각하는 분류"
        char     actual_category_code FK "실제 배출처"
        varchar  caution_level "CAUTION/DANGER"
        text     misconception_text
        text     reason_text
        text     safety_text
        boolean  is_active
    }
    BUILDING_RULE {
        int         rule_id PK
        int         building_id FK
        char        category_code FK
        text        override_text
        date        effective_from
        date        effective_to
        timestamptz updated_at
    }
    DISPOSAL_RECORD {
        bigint      record_id PK
        uuid        client_session_id UK "멱등 키"
        bigint      user_id FK
        char        category_code FK
        smallint    confidence_pct
        varchar     confidence_band "HIGH/MEDIUM/LOW"
        char        second_category_code "2순위, NULL 허용"
        smallint    second_confidence_pct
        varchar     decision_source "AI/MANUAL"
        smallint    retake_count
        int         caution_id FK "NULL 허용"
        varchar     caution_level
        int         building_id FK "배출 당시 건물"
        int         applied_rule_id FK "적용된 규정, NULL 허용"
        smallint    inference_ms
        timestamptz disposed_at
        timestamptz created_at
        timestamptz deleted_at
    }
    POINT_LEDGER {
        bigint      ledger_id PK
        bigint      user_id FK
        bigint      record_id FK UK
        smallint    points
        varchar     point_reason "BASE/CAUTION_BONUS/DAILY_CAP"
        int         valid_seq "유효 배출 순번, 상한 초과면 NULL(v1.4)"
        date        earned_date "한국 시간 기준 날짜"
        timestamptz created_at
    }
    BADGE {
        varchar  badge_code PK
        varchar  badge_name
        text     condition_text
        varchar  badge_kind "START/HABIT/SKILL/EXPLORE(v1.4)"
        varchar  condition_type
        int      condition_value
        smallint condition_window_days "기간 조건 일수(v1.4)"
        smallint display_order
        boolean  is_active
    }
    USER_BADGE {
        bigint      user_badge_id PK
        bigint      user_id FK
        varchar     badge_code FK
        timestamptz awarded_at
        bigint      record_id FK "획득시킨 배출 세션(v1.4)"
    }
    WEEKLY_RANKING {
        bigint      ranking_id PK
        char        week_key "2026-W39"
        int         building_id FK
        bigint      user_id FK
        int         weekly_points
        int         rank_no
        timestamptz first_reached_at "동점 처리용"
        timestamptz aggregated_at
    }
    AI_MODEL_RELEASE {
        int         model_id PK
        varchar     model_version UK
        varchar     file_url
        int         file_size_bytes
        char        checksum_sha256
        boolean     is_current
        timestamptz released_at
    }
```

### 1.3 표 목록과 03 기능명세서 대응

| # | 표(테이블) 이름 | 우리말 이름 | 03 문서 D 번호 | 지원 FR | 성격 |
|:--:|---|---|:--:|:--:|---|
| T-01 | `app_user` | 익명 사용자 | D-1 | FR-06·07·09 | 활동 |
| T-02 | `disposal_record` | 배출 기록(배출 세션) | D-2 | FR-05·06·09 | 활동 |
| T-03 | `point_ledger` | 포인트 이력 (서버 내부 계산용) | D-3 | FR-06·07·09 | 활동 |
| T-04 | `user_badge` | 보유 뱃지 | D-4 | FR-07 | 활동 |
| T-05 | `weekly_ranking` | 주간 랭킹 집계 | D-5 | FR-07 | 집계 |
| T-06 | `waste_category` | 7대 분류 공통코드 | D-6 | FR-02·03 | 기준정보 |
| T-07 | `disposal_guide` | 배출 안내 문구 | D-7 | FR-03 | 기준정보 |
| T-08 | `guide_step` | 배출 행동 단계 | D-7(분리) | FR-03 | 기준정보 |
| T-09 | `caution_item` | "주의" 품목 마스터 | D-8 | FR-04 | 기준정보 |
| T-10 | `building_rule` | 건물별 규정 | D-9 | FR-08 | 기준정보 |
| T-11 | `building` | 기숙사 건물 | D-9(분리) | FR-07·08 | 기준정보 |
| T-12 | `campus` | 캠퍼스 | D-9(분리) | FR-08 | 기준정보 |
| T-13 | `badge` | 뱃지 카탈로그 (5종) | D-4(분리) | FR-07 | 기준정보 |
| T-14 | `ai_model_release` | AI 모델 배포 정보 | D-10 | FR-02 | 기준정보 |
| ~~T-15~~ | ~~`collection_schedule`~~ | **폐기 (2026-10-09)** — 만들지 않음. 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음 | ~~D-11~~ | ~~FR-10~~ | — |

> **D-7을 `disposal_guide` + `guide_step` 두 개로 나눈 이유** — 03 기능명세서 FR-03 출력이 "행동 단계 목록(1.비우기 → 2.헹구기 → 3.라벨 떼기 → 4.압착)"처럼 **여러 줄**입니다. 한 칸에 몰아 넣으면 순서를 바꾸거나 한 단계만 고치기 어려워서 별도 표로 뺐습니다.
> **D-9를 `building_rule` + `building` + `campus`로 나눈 이유** — 건물 이름이 규정마다 반복되면 이름을 고칠 때 여러 줄을 동시에 고쳐야 합니다. 건물 정보를 한 곳에 모으면 그런 어긋남이 생기지 않습니다.
> **(v1.8) T-15 폐기** — v1.6에서 03 D-11 "수거 요일표"를 T-15로 두었으나, 2026-10-09 FR-10·D-11 폐기로 표를 만들지 않습니다. **활성 표는 T-01~T-14, 14개**입니다.

---

## 2. 표(테이블) 정의서 — 데이터 사전

> 표기 규칙: **필수** = 비어 있으면 안 되는 칸(NOT NULL) · **PK** 기본키 · **FK** 외래키 · **UK** 중복 불가

### T-01. `app_user` — 익명 사용자 (D-1)

배출 기록·레벨·뱃지가 "누구 것인지" 구분하는 표입니다. **이름·학번·전화번호·이메일은 칸 자체를 만들지 않았습니다** (NFR-21).

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `user_id` | bigserial | ✅ | PK | 내부 일련번호 | 1024 |
| `device_uuid` | uuid | ✅ | UK | **익명 기기 식별자.** 앱이 처음 실행될 때 기기에서 만들어 보낸 임의 값 (가정 A-D1) | `7f3a1c2e-9b44-4f10-8d21-...` |
| `nickname` | varchar(30) | ✅ | UK | 랭킹에 보여줄 별명. **서버가 자동 생성** (가정 A-D2) | `초록다람쥐37` |
| `building_id` | int | | FK→`building` | 소속 기숙사 건물. **아직 안 골랐으면 비어 있음**(NULL) — FR-07 예외 "소속 미선택" 처리용 | 3 |
| `total_points` | int | ✅ | | 누적 점수. `point_ledger` 합계를 미리 더해 둔 값(조회 속도용). **서버 내부 계산용**(랭킹 집계·장부 대조)이며 사용자에게 주된 지표로 노출하지 않음 (NFR-29) | 340 |
| `created_at` | timestamptz | ✅ | | 기기가 처음 등록된 시각 | `2026-09-21T10:00:00Z` |
| `last_seen_at` | timestamptz | ✅ | | 마지막으로 서버를 부른 시각. 오래된 기기 정리 기준 | `2026-10-02T08:31:00Z` |
| `device_binding_code` | varchar(12) | | | 기기 이어받기용 일회성 코드. **6주차 구현 범위 밖**(가정 A-D1 한계 대비용 자리만 마련) | `null` |
| `deleted_at` | timestamptz | | | 사용자가 전체 삭제를 요청한 시각. 비어 있으면 사용 중 | `null` |

- **제약**: `total_points >= 0`
- **(v1.4) 누적 유효 배출 횟수·현재 레벨 칸을 두지 않은 이유** — 03 D-1의 두 값은 `point_ledger.valid_seq`의 최댓값과 레벨표(§3.8)로 계산하는 **파생 값**입니다. 칸으로 두면 장부와 어긋날 수 있고, 레벨표가 바뀔 때마다 모든 줄을 고쳐야 합니다 (§0.3 비교, 가정 A-D9).
- **왜 `device_uuid`를 PK로 쓰지 않았나** — UUID는 길어서 다른 표에서 참조할 때마다 용량·속도 손해가 큽니다. 짧은 숫자 `user_id`를 내부 연결용으로 쓰고, `device_uuid`는 바깥(API)에서만 씁니다.

---

### T-02. `disposal_record` — 배출 기록 (배출 세션) (D-2)

"사진 한 장 → 판정 → 배출 완료"까지의 한 번(02 기획서 4.2 "배출 세션")을 1줄로 남깁니다. **이 서비스에서 가장 자주 쌓이는 표**입니다.

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `record_id` | bigserial | ✅ | PK | 기록 번호 | 58213 |
| `client_session_id` | uuid | ✅ | UK | **기기가 만든 세션 번호.** 버튼 연타·새로고침으로 같은 세션이 두 번 와도 1건만 저장하기 위한 멱등 키 (FR-06 예외) | `c1b0...` |
| `user_id` | bigint | ✅ | FK→`app_user` | 누구의 기록인가 | 1024 |
| `category_code` | char(2) | ✅ | FK→`waste_category` | **최종 분류** C1~C7 (사용자가 직접 골랐으면 그 값) | `C2` |
| `confidence_pct` | smallint | | | 1순위 신뢰도 0~100. 사용자가 직접 고른 경우(MANUAL) 비어 있음 | 72 |
| `confidence_band` | varchar(6) | ✅ | | `HIGH`/`MEDIUM`/`LOW` — FR-05 3구간 (§3.2) | `MEDIUM` |
| `second_category_code` | char(2) | | FK→`waste_category` | 2순위 분류 (FR-02 출력) | `C3` |
| `second_confidence_pct` | smallint | | | 2순위 신뢰도 | 24 |
| `decision_source` | varchar(6) | ✅ | | `AI`(모델 판정) / `MANUAL`(사용자 직접 선택) — FR-05 예외 "사용자가 직접 고름" 표시 | `AI` |
| `retake_count` | smallint | ✅ | | 이 세션에서 다시 찍은 횟수 (FR-05 "3회 후 수동 선택" 근거) 기본값 0 | 1 |
| `caution_id` | int | | FK→`caution_item` | "주의" 판정이 붙었다면 어느 품목인지 | 4 |
| `caution_level` | varchar(7) | ✅ | | `NONE`/`CAUTION`/`DANGER` (§3.3). 기록 당시 값을 그대로 보존 | `CAUTION` |
| `building_id` | int | | FK→`building` | **배출 당시** 소속 건물. 사용자가 나중에 건물을 바꿔도 과거 기록은 안 바뀜 | 3 |
| `applied_rule_id` | int | | FK→`building_rule` | 이때 덮어쓰기로 적용된 건물 규정 (FR-08 출처 표시용) | 12 |
| `guide_revision` | int | | | 이때 보여준 안내 문구의 판(版) 번호. FR-09 "그때 받았던 안내를 다시 보기"용 | 3 |
| `inference_ms` | smallint | | | 기기에서 판정에 걸린 시간(밀리초). NFR-05 측정용 | 640 |
| `disposed_at` | timestamptz | ✅ | | 사용자가 [배출 완료]를 누른 시각 | `2026-09-21T11:02:10Z` |
| `created_at` | timestamptz | ✅ | | 서버에 기록이 저장된 시각 (오프라인 후 지연 전송이면 `disposed_at`보다 늦음) | `2026-09-21T11:05:44Z` |
| `deleted_at` | timestamptz | | | 사용자가 이 기록을 지운 시각 (논리 삭제, 가정 A-D3) | `null` |

- **제약**: `confidence_pct BETWEEN 0 AND 100` · `second_confidence_pct BETWEEN 0 AND 100` · `retake_count >= 0` · `decision_source = 'MANUAL'`이면 `confidence_pct`는 비어 있어도 됨
- **여기에 없는 칸 (의도적)**: 사진 파일, 사진 주소(URL), 사진 해시, 위치(GPS) — §5.2 참조

---

### T-03. `point_ledger` — 포인트 이력 (D-3)

점수를 언제·왜 얼마 받았는지 한 줄씩 쌓는 장부입니다. `app_user.total_points`는 이 장부의 합계를 미리 더해 둔 값일 뿐이고, **정답은 항상 이 표**입니다.
**(v1.4) 서버 내부 계산용** — 하루 상한·"주의" 가산·주간 랭킹 집계에 쓰고, 사용자에게 점수를 주된 지표로 보여주지 않습니다(NFR-29). 동시에 **유효 배출 세션의 정답 장부**여서 레벨·뱃지 횟수도 이 표에서 셉니다 (가정 A-D10).

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `ledger_id` | bigserial | ✅ | PK | 이력 번호 | 90112 |
| `user_id` | bigint | ✅ | FK→`app_user` | 누구의 점수인가 | 1024 |
| `record_id` | bigint | ✅ | FK→`disposal_record`, UK | 어느 배출 기록으로 받았는가. **한 기록당 딱 1줄**(중복 적립 차단) | 58213 |
| `points` | smallint | ✅ | | 이번에 받은 점수(내부 계산용). 상한 초과 시 0 | 15 |
| `point_reason` | varchar(16) | ✅ | | `BASE`(기본 10점) / `CAUTION_BONUS`(주의 품목 +5 포함) / `DAILY_CAP`(상한 초과로 0점) (§3.5) | `CAUTION_BONUS` |
| `valid_seq` | int | | UK(`user_id`와 함께) | **(v1.4) 이 세션이 그 사용자의 몇 번째 유효 배출인가** (1부터). 하루 상한 초과(`DAILY_CAP`)면 비어 있음(NULL) = 레벨 횟수에 넣지 않음. 누적 횟수·레벨업·"첫 걸음/5번의 약속" 판정과 EP-12 재전송 응답 복원의 근거 (§0.3·§3.8) | 15 |
| `earned_date` | date | ✅ | | **한국 시간 기준 날짜** — (v1.4 명확화) 그 세션 `disposed_at`(실제 배출 시각)의 한국 날짜. 하루 적립 상한(20세션)과 "일주일 지킴이" 날짜 세기에 이 칸을 씀 (가정 A-D5·A-D8·A-D11) | `2026-09-21` |
| `created_at` | timestamptz | ✅ | | 적립 시각 | `2026-09-21T11:05:44Z` |

- **제약**: `points BETWEEN 0 AND 100` · (v1.4) `valid_seq >= 1` · `point_reason = 'DAILY_CAP'`이면 `valid_seq`는 비어 있고, 아니면 반드시 채움
- **(v1.4) UK**: (`user_id`, `valid_seq`) — 같은 사람에게 같은 순번이 두 번 생기지 않음. 비어 있는(NULL) 줄끼리는 겹쳐도 됨 (IX-16)
- **왜 `record_id`에 UK를 걸었나** — FR-06 완료 판단 기준이 "배출 세션 1건당 정확히 1회 적립"입니다. 프로그램 실수로 두 번 넣으려 해도 **데이터베이스가 거부**하게 만들어, 코드가 아니라 구조로 막습니다.
- **삭제 정책** — 사용자가 기록을 지워도(`disposal_record.deleted_at` 설정) 이 표의 줄은 **지우지 않습니다** (가정 A-D3). 따라서 누적 유효 배출 횟수(= `valid_seq` 최댓값)와 레벨도 내려가지 않습니다.

---

### T-04. `user_badge` — 보유 뱃지 (D-4)

사용자가 받은 뱃지를 1줄씩 남깁니다. 뱃지 종류는 **v1.4 뱃지 5종**(첫 걸음·5번의 약속·일주일 지킴이·주의 헌터·7종 마스터 — T-13·§3.6)이며, 지급은 EP-12(배출 기록 등록) 한 묶음 처리 안에서 **종류별 1번만** 합니다 (NFR-30). 한 번 받은 뱃지는 기록을 지워도 회수하지 않습니다 (가정 A-D3).

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `user_badge_id` | bigserial | ✅ | PK | 일련번호 | 771 |
| `user_id` | bigint | ✅ | FK→`app_user` | 누구의 뱃지 | 1024 |
| `badge_code` | varchar(24) | ✅ | FK→`badge` | 어떤 뱃지 (T-13 카탈로그 코드) | `FIRST_STEP` |
| `awarded_at` | timestamptz | ✅ | | 획득 시각 | `2026-09-21T11:05:45Z` |
| `record_id` | bigint | | FK→`disposal_record` | **(v1.4) 이 뱃지를 받게 한 배출 세션.** EP-12 재전송 때 처음과 같은 "새 뱃지" 목록을 돌려주고, FR-09 기록 목록에 "그 배출로 받은 뱃지"를 보여주는 데 씀. 기준 변경 등으로 나중에 일괄 지급한 경우만 비어 있음 | 58214 |

- **UK**: (`user_id`, `badge_code`) — 같은 뱃지를 두 번 받지 않음 (NFR-30을 구조로 보장)

---

### T-05. `weekly_ranking` — 주간 랭킹 집계 (D-5)

미리 계산해 두는 표입니다 (가정 A-D6). **원본이 아니라 결과**이므로, 지워도 `point_ledger`에서 다시 만들 수 있습니다.

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `ranking_id` | bigserial | ✅ | PK | 일련번호 | 4402 |
| `week_key` | char(8) | ✅ | | 기준 주. `YYYY-Www` 형식, **한국 시간 월요일 시작** | `2026-W39` |
| `building_id` | int | ✅ | FK→`building` | 어느 건물 안의 순위인가 | 3 |
| `user_id` | bigint | ✅ | FK→`app_user` | 누구의 줄 | 1024 |
| `weekly_points` | int | ✅ | | 그 주에 쌓은 점수 합계 | 85 |
| `rank_no` | int | ✅ | | 순위 (1등부터) | 12 |
| `first_reached_at` | timestamptz | ✅ | | 그 점수에 **먼저 도달한 시각**. FR-07 "동점이면 먼저 도달한 사람이 위" 처리용 | `2026-09-24T19:11:00Z` |
| `participant_count` | int | ✅ | | 그 주 그 건물의 참여자 수 = **(v1.6 명확화) 그 주에 유효 배출을 1번 이상 한 사람 수(나 포함)** (가정 A-D17). FR-07 예외 "5명 미만이면 순위 대신 '이번 주 내 배출 N번'" 판정용(09 T-08로 3명→5명 상향) | 27 |
| `aggregated_at` | timestamptz | ✅ | | 마지막 집계 시각. 화면의 "5분 전 기준" 표시에 그대로 씀 | `2026-09-24T19:15:00Z` |

- **UK**: (`week_key`, `building_id`, `user_id`)
- **(v1.6) 주 경계** — 한국 시간 **월요일 00:00:00에 새 주**가 시작되고 일요일 24:00(다음 월요일 00:00 직전)에 끝납니다(§3.7). 새 주의 첫 집계(5분 주기)가 돌기 전에는 이 표에 새 `week_key` 줄이 아직 없으므로, 07 EP-16은 참여자 0명(= 5명 미만 예외)으로 응답하고 "이번 주 내 배출 N번"은 이 표가 아니라 `point_ledger`에서 바로 셉니다(IX-08).

---

### T-06. `waste_category` — 7대 분류 공통코드 (D-6)

02 기획서 4.1을 그대로 옮긴 표. **줄이 7개로 고정**입니다.

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `category_code` | char(2) | ✅ | PK | `C1`~`C7` | `C2` |
| `category_name` | varchar(20) | ✅ | UK | 분류명 | `플라스틱` |
| `icon_key` | varchar(30) | ✅ | | 화면 아이콘 이름 (05 UI 문서와 맞춤) | `icon-plastic` |
| `color_hex` | char(7) | ✅ | | 대표 색. NFR-15 명암비 4.5:1을 만족하는 값만 사용 | `#1F7A4D` |
| `display_order` | smallint | ✅ | | 화면 정렬 순서 | 2 |
| `is_active` | boolean | ✅ | | 사용 여부. 02 기획서 6.1 "정확도 미달 시 7종→5종 축소" 대비 | `true` |

> **`is_active`를 둔 이유** — 02 기획서 6.1 단계별 통과 기준에 "4주 말 정확도 미달 시 분류를 7종→5종으로 축소 검토"가 있습니다. 그때 줄을 지우면 과거 기록이 끊어지므로, **끄기만** 할 수 있게 했습니다.

---

### T-07. `disposal_guide` — 배출 안내 문구 (D-7)

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `guide_id` | serial | ✅ | PK | 안내 번호 | 2 |
| `category_code` | char(2) | ✅ | FK→`waste_category`, UK | 어느 분류의 기본 안내인가 (분류당 1건) | `C2` |
| `headline` | varchar(60) | ✅ | | 한 줄 요약 | `내용물을 비우고 헹군 뒤 배출하세요` |
| `reason_text` | text | ✅ | | **왜 그런지 이유** (02 기획서 1.3 이 프로젝트의 핵심) | `음식물이 남으면 재활용 공정에서...` |
| `source_label` | varchar(40) | ✅ | | 출처 표시 | `전국 공통 기준` |
| `revision` | int | ✅ | | 판(版) 번호. 문구를 고칠 때마다 1씩 올림 | 3 |
| `updated_at` | timestamptz | ✅ | | 마지막 수정 시각 | `2026-10-20T02:00:00Z` |

---

### T-08. `guide_step` — 배출 행동 단계 (D-7 분리)

FR-03 출력의 "1. 비우기 → 2. 헹구기 → 3. 라벨 떼기 → 4. 압착" 목록입니다.

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `step_id` | serial | ✅ | PK | 단계 번호 | 14 |
| `guide_id` | int | ✅ | FK→`disposal_guide` | 어느 안내에 속하는가 | 2 |
| `step_order` | smallint | ✅ | | 몇 번째 단계인가 | 3 |
| `step_text` | varchar(80) | ✅ | | 할 행동 한 줄 | `라벨을 떼어내세요` |

- **UK**: (`guide_id`, `step_order`)

---

### T-09. `caution_item` — "주의" 품목 마스터 (D-8)

02 기획서 4.3 표를 그대로 담습니다. **이 서비스의 차별점(1.3절)이 들어 있는 표**입니다.

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `caution_id` | serial | ✅ | PK | 품목 번호 | 4 |
| `item_name` | varchar(40) | ✅ | UK | 품목명 | `영수증` |
| `misunderstood_as_code` | char(2) | ✅ | FK→`waste_category` | **사람들이 착각하는 분류** | `C1` (종이) |
| `actual_category_code` | char(2) | ✅ | FK→`waste_category` | **실제 배출처** | `C7` (일반쓰레기) |
| `caution_level` | varchar(7) | ✅ | | `CAUTION`(주의) / `DANGER`(위험, 예: 깨진 유리) (§3.3) | `CAUTION` |
| `misconception_text` | varchar(100) | ✅ | | 오해-실제 대비 문구 | `종이처럼 보이지만 영수증은 감열지예요` |
| `reason_text` | text | ✅ | | 왜 그런지 | `열로 글자를 내는 특수 종이라 재활용 공정에서 걸러집니다` |
| `safety_text` | text | | | **위험 등급일 때 먼저 보여줄 안전 안내** (FR-04 예외) | `신문지에 싸서 버리세요` |
| `ask_back_text` | varchar(100) | | | AI가 구분 못 할 때 되묻는 한 줄 (FR-04 예외) | `혹시 영수증·코팅지인가요?` |
| `is_active` | boolean | ✅ | | 사용 여부 (목록은 3주차 확정 예정) | `true` |

- **제약**: `caution_level = 'DANGER'`이면 `safety_text` 필수
- **초기 데이터 8건** (02 기획서 4.3): 영수증 · 코팅 광고전단 · 종이컵 · 기름 묻은 치킨 상자 · 깨진 유리(DANGER) · 칫솔/볼펜 · 오염된 스티로폼 · 조개껍데기/뼈
- **(v1.6) 이유 복습 카드(FR-04 출력, SCR-08 ⑤)도 이 표의 `reason_text`를 그대로 씁니다.** 배출 완료 시트에서 `caution_level`이 `CAUTION`·`DANGER`인 품목만 "기억해 두세요" 카드 1장에 이 문장을 보여주고(일반 품목 `NONE`은 표시 안 함), 카드를 봤는지는 저장하지 않습니다. 새 칸·새 표 없음 (가정 A-D16). 문구를 고치면 결과 화면(SCR-05)과 카드가 **함께** 바뀌므로 따로 맞출 필요가 없습니다.

---

### T-10. `building_rule` — 건물별 규정 (D-9)

기본 안내 문구를 **덮어쓰는** 규정입니다 (FR-08).

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `rule_id` | serial | ✅ | PK | 규정 번호 | 12 |
| `building_id` | int | ✅ | FK→`building` | 어느 건물 규정인가 | 1 (진리관) |
| `category_code` | char(2) | ✅ | FK→`waste_category` | 어느 분류를 덮어쓰는가 | `C3` |
| `override_text` | text | ✅ | | 덮어쓸 안내 문구 | `비닐은 3층 별도 수거함에 넣어 주세요` |
| `source_label` | varchar(40) | ✅ | | 화면 출처 표시 | `진리관 2026-09 기준` |
| `effective_from` | date | ✅ | | 적용 시작일. **미래면 아직 적용 안 함** (FR-08 예외) | `2026-09-01` |
| `effective_to` | date | | | 적용 종료일. 비어 있으면 계속 유효 | `null` |
| `updated_at` | timestamptz | ✅ | | 마지막 수정 시각 | `2026-09-15T01:00:00Z` |

- **UK**: (`building_id`, `category_code`, `effective_from`) — 같은 건물·같은 분류에 같은 날짜로 두 규정이 생기지 않게 함
- **제약**: `effective_to IS NULL OR effective_to >= effective_from`
- **(v1.8) 수거 요일·배출 시간은 다루지 않습니다** — v1.6에서 T-15로 따로 두었던 수거 요일 규칙은 2026-10-09 폐기(이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음). 이 표는 분류 안내 문구 덮어쓰기만 담습니다.

---

### T-11. `building` — 기숙사 건물 (D-9 분리)

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `building_id` | serial | ✅ | PK | 건물 번호 | 1 |
| `campus_id` | smallint | ✅ | FK→`campus` | 어느 캠퍼스 | 1 |
| `building_code` | varchar(20) | ✅ | UK | 건물 코드 (API에서 쓰는 값) | `DORM-A` |
| `building_name` | varchar(40) | ✅ | | 건물명 (국립순천대학교 기숙사 실제 이름) | `진리관` |
| `note` | varchar(40) | | | **(v1.5) 화면에 작게 붙이는 보조 안내 글자.** 비어 있으면(NULL) 아무것도 안 보여줌. **표시 전용** — 순위 계산·참여자 수·권한(누가 무엇을 볼 수 있나) 판정에는 **쓰지 않음** (가정 A-D12) | `남녀 함께 쓰는 기숙사` (웅지관만) |
| `display_order` | smallint | ✅ | | 목록 정렬 순서 | 1 |
| `is_active` | boolean | ✅ | | 선택 가능 여부 | `true` |

- **(v1.5) 초기 데이터(시드) 5행** — 국립순천대학교 기숙사 5곳 (사용자 확인, 02 기획서 "대상 학교·기숙사"). 모두 `campus_id` = 1, `is_active` = `true`.

| `building_id` | `building_code` | `building_name` | `note` | `display_order` |
|:--:|---|---|---|:--:|
| 1 | `DORM-A` | 진리관 | NULL | 1 |
| 2 | `DORM-B` | 웅지관 | `남녀 함께 쓰는 기숙사` | 2 |
| 3 | `DORM-C` | 청운관 | NULL | 3 |
| 4 | `DORM-D` | 향림관 | NULL | 4 |
| 5 | `DORM-E` | 창조관 | NULL | 5 |

- 기존 예시 코드 `DORM-A`·`DORM-B`는 그대로 쓰고 이름만 실제 이름으로 바꿨습니다(07 API 예시와 호환). 웅지관 외 다른 건물의 성별 구분은 **확인된 정보가 없어 적지 않습니다**(`note` = NULL).
- **(v1.5) 건물이 5개로 고정될 때 데이터 모델 영향 점검**
  - 인덱스: `building` 표는 5줄뿐이라 IX-14(건물 코드 고유)만으로 충분하고 추가 인덱스는 필요 없습니다. `note`에는 인덱스를 두지 않습니다(조회 조건으로 쓰지 않음).
  - 참여자 수·랭킹(5명 기준): 랭킹은 **건물별로 따로** 매기므로(T-05), 5명 미만 숨김 판정도 건물마다 따로 합니다. 사용자가 5개 건물로 나뉘는 만큼 **이용자가 적은 건물은 순위가 숨겨지는 주가 생길 수 있음**을 화면 안내(04)에서 고려해야 합니다. 표 구조 변경은 필요 없습니다.
  - 그 밖: 건물 추가·폐쇄는 줄 추가 또는 `is_active` = `false`로 처리하므로 구조는 그대로 유효합니다.

---

### T-12. `campus` — 캠퍼스 (D-9 분리, 가정 A-D7)

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `campus_id` | smallserial | ✅ | PK | 캠퍼스 번호 | 1 |
| `campus_code` | varchar(20) | ✅ | UK | 캠퍼스 코드 | `MAIN` |
| `campus_name` | varchar(40) | ✅ | | 캠퍼스명 | `본교 캠퍼스` |

---

### T-13. `badge` — 뱃지 카탈로그 (D-4 분리)

**(v1.4 기능 개편)** 03 기능명세서 FR-07의 **뱃지 5종**을 담는 기준정보 표입니다. 기존 초안 5종(첫 배출·7일 연속·주의 10회·7분류·누적 500점)을 개편안으로 **교체**했고, 레벨 체계(§3.8)로 대체된 "누적 500점" 뱃지는 **삭제**했습니다.

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `badge_code` | varchar(24) | ✅ | PK | 뱃지 코드 | `CAUTION_HUNTER` |
| `badge_name` | varchar(30) | ✅ | | 뱃지 이름 | `주의 헌터` |
| `badge_kind` | varchar(8) | ✅ | | **(v1.4) 뱃지 종류** `START`(시작) / `HABIT`(습관) / `SKILL`(실력) / `EXPLORE`(탐험) (§3.6) | `SKILL` |
| `condition_text` | varchar(80) | ✅ | | 사람이 읽는 달성 조건 = 화면의 **조건 힌트** | `"주의" 품목을 10번 올바르게 배출하면 받아요` |
| `condition_type` | varchar(24) | ✅ | | 기계가 판정하는 조건 종류 (§3.6) | `CAUTION_COUNT` |
| `condition_value` | int | ✅ | | 조건 기준값 (횟수·일수·분류 수) | 10 |
| `condition_window_days` | smallint | | | **(v1.4)** 기간 조건의 날짜 범위. "최근 **7일** 중 5일"의 7. 기간 조건이 아니면 비어 있음 | `null` |
| `icon_key` | varchar(30) | ✅ | | 아이콘 이름 | `badge-caution-hunter` |
| `display_order` | smallint | ✅ | | **(v1.4)** 뱃지 화면 정렬 순서 | 4 |
| `is_active` | boolean | ✅ | | 사용 여부 | `true` |

- **제약**: `condition_type = 'ACTIVE_DAYS'`이면 `condition_window_days` 필수이고 `condition_value <= condition_window_days`
- **초기 데이터 5건 (v1.4 개편안 — 03 기능명세서 FR-07 "뱃지 5종")**

| `badge_code` | `badge_name` | `badge_kind` | `condition_type` | `condition_value` | `condition_window_days` | `condition_text` (조건 힌트) | `icon_key` | `display_order` |
|---|---|:--:|:--:|:--:|:--:|---|---|:--:|
| `FIRST_STEP` | 첫 걸음 | `START` | `VALID_COUNT` | 1 | — | 첫 배출을 완료하면 받아요 | `badge-first-step` | 1 |
| `PROMISE_5` | 5번의 약속 | `START` | `VALID_COUNT` | 5 | — | 배출을 5번 완료하면 받아요 | `badge-promise-5` | 2 |
| `WEEK_KEEPER` | 일주일 지킴이 | `HABIT` | `ACTIVE_DAYS` | 5 | 7 | 최근 7일 중 5일 이상 배출하면 받아요 | `badge-week-keeper` | 3 |
| `CAUTION_HUNTER` | 주의 헌터 | `SKILL` | `CAUTION_COUNT` | 10 | — | "주의" 품목을 10번 올바르게 배출하면 받아요 | `badge-caution-hunter` | 4 |
| `CATEGORY_MASTER` | 7종 마스터 | `EXPLORE` | `ALL_CATEGORY` | 7 | — | 7가지 분류를 한 번씩 모두 배출하면 받아요 | `badge-category-master` | 5 |

> **기존 코드 → v1.4 코드** — `FIRST_DISPOSAL`→`FIRST_STEP`(이름만 변경) · `STREAK_7`→`WEEK_KEEPER`(**7일 연속 → 최근 7일 중 5일 이상**으로 완화) · `CAUTION_MASTER`→`CAUTION_HUNTER`(이름 변경, 조건 10회 동일) · `ALL_CATEGORY`→`CATEGORY_MASTER`(조건 종류 이름과 겹치지 않게 변경) · `POINT_500`(누적 500점) → **삭제** · `PROMISE_5` **신규**. 아직 구현 전(6주차)이라 옮겨 줄 실제 데이터는 없습니다.
> 모든 횟수는 **유효 배출 세션**(하루 상한 이내, 가정 A-D10) 기준입니다.

---

### T-14. `ai_model_release` — AI 모델 배포 정보 (D-10)

**모델 파일 자체는 이 표에 넣지 않습니다.** 파일은 따로 올려 두고, 여기에는 "어디서 받는가"만 적습니다.

| 컬럼명 | 자료형 | 필수 | 키 | 설명 | 예시 |
|---|---|:--:|:--:|---|---|
| `model_id` | serial | ✅ | PK | 일련번호 | 3 |
| `model_version` | varchar(16) | ✅ | UK | 모델 버전 | `v0.3` |
| `file_url` | varchar(300) | ✅ | | 모델 파일(TFLite) 내려받기 주소 | `https://.../model_v0_3.tflite` |
| `file_size_bytes` | int | ✅ | | 파일 크기. NFR-08 "20MB 이하" 확인용 | 14680064 |
| `checksum_sha256` | char(64) | ✅ | | 파일이 깨지지 않았는지 확인하는 검사값 (FR-02 예외 "모델 깨짐") | `a3f1...` |
| `input_size` | smallint | ✅ | | 모델 입력 크기 (FR-01 전처리 224) | 224 |
| `is_current` | boolean | ✅ | | 지금 배포 중인 버전인가 | `true` |
| `released_at` | timestamptz | ✅ | | 배포 시각 | `2026-10-12T05:00:00Z` |

- **제약**: `is_current = true`인 줄은 **항상 1개만** (부분 고유 인덱스로 강제)

---

### T-15. ~~`collection_schedule` — 수거 요일·배출 시간~~ — 폐기 (2026-10-09)

> **폐기 (2026-10-09, 팀 결정)** — 03 D-11 수거 요일표·FR-10 폐기로 **이 표는 만들지 않습니다**(시드 7행 포함). 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음. 번호 T-15는 다시 쓰지 않습니다. v1.6~v1.7의 컬럼·제약·시드는 변경이력으로만 확인합니다.

---

## 3. 공통코드 · 상태값

> 여기 있는 값들은 프로그램 여기저기에 흩어져 있으면 반드시 어긋납니다. **한곳에 모아 두고 07 API명세서·04 화면설계서가 같은 값을 씁니다.**

### 3.1 분류코드 `category_code` (02 기획서 4.1)

| 코드 | 분류명 | 대표 품목 | 대표 배출 행동 |
|:--:|---|---|---|
| `C1` | 종이 | 신문, 박스, 책, 종이봉투 | 테이프·스티커 제거, 접어서 배출 |
| `C2` | 플라스틱 | 페트병, 플라스틱 용기, 뚜껑 | 내용물 비우고 헹굼, 라벨 제거, 압착 |
| `C3` | 비닐 | 과자봉지, 라면봉지, 비닐봉투 | 이물질 제거 후 모아서 배출 |
| `C4` | 캔·고철 | 음료캔, 통조림, 금속 조각 | 내용물 비우고 헹굼, 압착 |
| `C5` | 유리 | 유리병, 유리잔 | 내용물 비움, 뚜껑 분리, 깨진 유리는 일반쓰레기 |
| `C6` | 음식물 | 남은 음식, 과일 껍질 | 물기 제거, 뼈·껍데기는 제외 |
| `C7` | 일반쓰레기 | 영수증, 기저귀, 칫솔, 코팅종이 | 종량제 봉투에 배출 |

### 3.2 신뢰도 구간 `confidence_band` (FR-05)

| 값 | 뜻 | 기준 | 화면 동작 |
|:--:|---|---|---|
| `HIGH` | 확신 | 80% 이상 | 결과를 그대로 보여줌 |
| `MEDIUM` | 보통 | 60% 이상 80% 미만 | "확실하지 않아요" 표시 + 2순위 후보 함께 |
| `LOW` | 낮음 | 60% 미만 | 단정하지 않고 재촬영 권유 |

> 경계값 60·80은 **임시안**입니다(03 기능명세서 §6.1). 4주차 모델 v0.2 측정 후 바뀔 수 있어, 프로그램 안에 숫자를 박지 않고 **설정값으로 둡니다.** 이미 저장된 기록의 `confidence_band`는 **그때 기준으로 판정된 값 그대로** 두고 소급 변경하지 않습니다.

### 3.3 경고 등급 `caution_level` (FR-04)

| 값 | 뜻 | 화면 | 비고 |
|:--:|---|---|---|
| `NONE` | 해당 없음 | 경고 없음 | 기본값 |
| `CAUTION` | 주의 | ⚠ 배지 + 오해/실제 대비 문구 | 사람들이 흔히 틀리는 품목 |
| `DANGER` | 위험 | 🔴 배지 + **안전 안내를 먼저** 표시 | 깨진 유리 등. `safety_text` 필수 |

### 3.4 판정 출처 `decision_source` (FR-05 예외)

| 값 | 뜻 | 남기는 이유 |
|:--:|---|---|
| `AI` | 모델이 판정 | 기본 |
| `MANUAL` | 사용자가 7대 분류에서 직접 선택 | 모델이 자주 틀리는 지점을 찾는 개선 자료 (03 FR-05 예외) |

### 3.5 점수 사유 `point_reason` (FR-06, 서버 내부 계산용)

| 값 | 점수 | 뜻 |
|:--:|:--:|---|
| `BASE` | 10 | 기본 적립 |
| `CAUTION_BONUS` | 15 | 기본 10 + "주의" 품목 올바른 배출 가산 5 |
| `DAILY_CAP` | 0 | 하루 상한(20세션) 초과. **점수는 0이지만 기록은 남김.** (v1.4) **레벨 횟수에도 넣지 않음** (`valid_seq` 비어 있음) |

> 10점·5점·20세션은 **임시안**입니다(03 기능명세서 §6.1, 7주차 확정). 표 구조는 값이 바뀌어도 그대로 씁니다.
> **(v1.4) 점수는 서버 내부 계산용입니다** — 하루 상한·"주의" 가산·주간 랭킹 집계에만 쓰고, 화면의 주된 지표로 보여주지 않습니다 (NFR-29). 사용자에게는 레벨(§3.8)·뱃지(§3.6)로 보여줍니다.

### 3.6 뱃지 조건 종류 `condition_type` · 뱃지 종류 `badge_kind` (FR-07) — v1.4 개편

**뱃지 조건 종류** — 모두 **유효 배출 세션**만 셉니다(가정 A-D10). 기록을 지워도 셈에서 빼지 않습니다(가정 A-D3).

| 값 | 판정 방법 (쉬운 말) | 판정에 쓰는 데이터 | 해당 뱃지 |
|:--:|---|---|---|
| `VALID_COUNT` | 누적 유효 배출이 N회 이상 | 이번 세션의 `point_ledger.valid_seq` ≥ N (따로 셀 필요 없음) | `FIRST_STEP`(1회) · `PROMISE_5`(5회) |
| `ACTIVE_DAYS` | 최근 W일(이번 배출일 포함, 한국 날짜) 중 유효 배출한 날이 N일 이상 | `point_ledger`에서 `valid_seq`가 있는 줄의 서로 다른 `earned_date` 수 (IX-08) | `WEEK_KEEPER`(최근 7일 중 5일) |
| `CAUTION_COUNT` | "주의" 품목을 올바르게 배출한 유효 세션이 N건 이상 | `point_reason = 'CAUTION_BONUS'`인 줄 수 (IX-08) — FR-06 "주의" 가산과 **같은 기준** | `CAUTION_HUNTER`(10회) |
| `ALL_CATEGORY` | 사용 중인 분류를 모두 1회 이상 | 유효 세션 줄과 연결된 `disposal_record.category_code`의 서로 다른 개수 = 사용 중(`is_active`) 분류 수 | `CATEGORY_MASTER`(7종) |

- **없앤 조건 종류**: `STREAK_DAYS`(N일 연속) → `ACTIVE_DAYS`로 대체 / `TOTAL_POINTS`(누적 N점) → 레벨 체계(§3.8)로 대체되어 삭제
- **판정 시점** — EP-12 한 묶음 처리 안에서 **아직 받지 않은 뱃지만** "조건을 만족했는가(이상)"로 확인합니다. "이번에 처음 넘었는가(같음)"로 보지 않으므로, 판정 조회가 실패해 지급을 보류한 뱃지도 **다음 배출 때 지급**됩니다 (03 FR-07 예외). 같은 뱃지는 UK(`user_id`, `badge_code`)로 두 번 들어갈 수 없습니다 (NFR-30).
- **분류가 5종으로 줄면**(02 기획서 6.1) `CATEGORY_MASTER`의 `condition_value`를 사용 중 분류 수로 함께 고칩니다(이름 "7종 마스터"도 함께 검토).

**뱃지 종류** `badge_kind`

| 값 | 화면 이름 | 뜻 | 해당 뱃지 |
|:--:|---|---|---|
| `START` | 시작 | 처음 쓰는 사람이 금방 받는 뱃지 | 첫 걸음, 5번의 약속 |
| `HABIT` | 습관 | 꾸준히 쓰는 습관 | 일주일 지킴이 |
| `SKILL` | 실력 | 헷갈리는 품목을 맞게 버린 실력 | 주의 헌터 |
| `EXPLORE` | 탐험 | 여러 분류를 두루 경험 | 7종 마스터 |

**"일주일 지킴이" 판정 데이터 점검**

| 질문 | 답 |
|---|---|
| 7일 **연속**이 아니라 **최근 7일 중 5일 이상**을 판정할 수 있나? | 예. 연속 여부를 볼 필요 없이 "최근 7일 동안 배출한 서로 다른 날짜 수"만 세면 됩니다 |
| 기존 `disposal_record`만으로 충분한가? | **날짜 자체는 충분합니다.** `disposed_at`을 한국 날짜로 바꾸면 배출한 날을 알 수 있고, 하루 상한 초과 세션은 그날 유효 세션이 이미 20건 있어야 생기므로 "기록이 있는 날 = 유효 배출이 있는 날"입니다. **새 칸은 필요 없습니다** |
| 그런데 왜 `point_ledger.earned_date`로 세나? | ① 기록을 지워도 셈에서 빼지 않기로 했는데(가정 A-D3), `disposal_record`의 목록 인덱스(IX-04)는 지운 줄을 제외합니다. ② `point_ledger`의 (`user_id`, `earned_date`) 인덱스(IX-08)를 그대로 쓸 수 있습니다. ③ 하루 상한과 **같은 날짜 기준**(가정 A-D11)이라 어긋나지 않습니다 |
| 하루의 기준은? | 한국 시간 0시~24시 (03 FR-07 주석, 임시). 7일 범위의 끝은 **이번 세션의 배출일**이라, 오프라인으로 늦게 보내도 판정이 달라지지 않습니다 |

### 3.7 주(週) 키 `week_key` 규칙 (FR-07)

- 형식 `YYYY-Www` (예: `2026-W39`)
- **한국 시간(Asia/Seoul) 월요일 00:00:00 ~ 일요일 23:59:59** 를 한 주로 봅니다 (가정 A-D5)
- 주가 바뀌면 지난 주 줄은 그대로 남기고, 새 `week_key`로 새 줄을 만듭니다 → FR-07 "지난 주 대비 변화" 표시가 가능해집니다
- **(v1.6) 팀 결정(2026-10-07) 정리** — 한 주 = **월 00:00 ~ 일 24:00**(한국 시간). **월요일 자정에 새 주**가 시작됩니다. 서버(집계·`earned_date`)는 **Asia/Seoul** 기준이고(가정 A-D5·A-D17), 앱의 날짜 판정·자정 넘김 갱신도 **한국 시간**(03 NFR-31, v1.7 정정 — 기기 시간대 설정과 무관)이라 서버와 언제나 같은 순간입니다

| 경계 사례 (한국 시간) | 어느 주? | 이유 |
|---|---|---|
| 일요일 23:59:59 배출 | **지난 주** (예: `2026-W41`) | 일요일 24:00 전 |
| 월요일 00:00:00 배출 | **새 주** (`2026-W42`) | 월요일 자정에 새 주 시작 |
| 월요일 01:00 배출 | **새 주** | 주는 달력 날짜(`earned_date`)로 셈 (새벽 배출도 그 날짜) |

- **참여자** = 그 주 그 건물에서 유효 배출을 **1번 이상** 한 사람(나 포함). **5명 미만이면** 순위표 대신 **"이번 주 내 배출 N번"**(FR-07 예외)

### 3.8 레벨 코드 `level_code` (FR-06) — v1.4 신설, 저장하지 않는 파생 값

03 기능명세서 3.8절 레벨표를 그대로 옮깁니다. **표(테이블)로 저장하지 않고 서버 설정값으로 둡니다** (가정 A-D9). 다만 `level_code` 값은 07 API 응답에 그대로 쓰이므로 여기 한곳에 모아 둡니다.

| 코드 | 화면 이름 | 필요 누적 유효 배출 횟수 |
|:--:|---|:--:|
| `LV1` | Lv.1 새싹 | 0 |
| `LV2` | Lv.2 풀잎 | 5 |
| `LV3` | Lv.3 나무 | 15 |
| `LV4` | Lv.4 숲 | 30 |
| `LV5` | Lv.5 지구 지킴이 | 50 (최고 레벨) |

**계산 규칙**

| 값 | 계산 방법 | 예 (누적 12번) |
|---|---|---|
| 누적 유효 배출 횟수 | 그 사용자의 `point_ledger.valid_seq` 최댓값 (없으면 0) — IX-16에서 1건만 읽음 | 12 |
| 현재 레벨 | 필요 횟수 ≤ 누적 횟수인 레벨 중 가장 높은 것 | `LV2` 풀잎 |
| 다음 레벨까지 남은 횟수 | 다음 레벨 필요 횟수 − 누적 횟수. **최고 레벨이면 없음(NULL)** → 화면은 "최고 레벨이에요" | 15 − 12 = 3 |
| 레벨업 여부 (이번 세션) | 이번 세션의 `valid_seq`가 레벨표의 필요 횟수(5·15·30·50) 중 하나와 **같으면** 레벨업 | 아니오 |
| 최고 레벨 여부 | 현재 레벨 = `LV5` | 아니오 |

- **레벨업이 정확히 1번인 이유 (NFR-30)** — 레벨업은 "순번이 경계값과 같을 때"만 일어나고, 같은 사람에게 같은 순번은 고유키(IX-16)로 **한 번만** 생깁니다. 하루 상한 초과 세션은 순번이 없어(NULL) 레벨업을 일으키지 않고, 50번 이후에는 경계값이 없어 레벨업이 없습니다.
- **필요 횟수(5·15·30·50)는 임시안**(7주차 조정)입니다. 운영 중에 바꾸면 이미 지난 경계값이 새로 생겨 같은 레벨업 알림이 다시 뜰 수 있으므로, **정식 운영 전(사용성 테스트 데이터 정리 시점)에 한 번만** 바꾸는 것을 원칙으로 합니다.

### 3.9 ~~(v1.6) 수거 규칙 코드 (FR-10)~~ — 폐기 (2026-10-09)

> **폐기 (2026-10-09)** — `schedule_type`·요일 번호·`window_start`·판정 규칙(03:00 경계)은 T-15·FR-10 전용이라 함께 거둡니다. 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음. 날짜·주 경계는 §3.7(한국 시간, 월 00:00 ~ 일 24:00)과 03 NFR-31을 따릅니다.

---

## 4. 관계 · 인덱스 정책

### 4.1 표 사이의 관계 정리

| 부모 표 | 자식 표 | 관계 | 부모가 지워지면 (ON DELETE) | 왜 |
|---|---|:--:|---|---|
| `campus` | `building` | 1:N | RESTRICT (막음) | 캠퍼스를 지우면 건물이 붕 뜸 |
| `building` | `building_rule` | 1:N | CASCADE (함께 삭제) | 건물이 없어지면 그 건물 규정도 의미 없음 |
| `building` | `app_user` | 1:N (NULL 허용) | SET NULL | 건물이 없어져도 사용자는 남아야 함 → 소속만 비움 |
| `building` | `weekly_ranking` | 1:N | RESTRICT | 과거 순위 기록 보존 |
| `waste_category` | `disposal_guide` | 1:1 | RESTRICT | 분류는 지우지 않고 `is_active=false`로 끔 |
| `waste_category` | `disposal_record` | 1:N | RESTRICT | **과거 기록의 분류는 절대 사라지면 안 됨** |
| `disposal_guide` | `guide_step` | 1:N | CASCADE | 안내가 없어지면 단계도 없음 |
| `app_user` | `disposal_record` | 1:N | RESTRICT | 논리 삭제만 함 (가정 A-D3) |
| `app_user` | `point_ledger` | 1:N | RESTRICT | 장부는 지우지 않음 |
| `app_user` | `user_badge` | 1:N | CASCADE | 사용자가 완전 파기되면 뱃지도 함께 |
| `disposal_record` | `point_ledger` | 1:0..1 | RESTRICT | 기록 1건당 적립 최대 1건 |
| `disposal_record` | `user_badge` | 1:N (NULL 허용) | SET NULL | (v1.4) 뱃지를 받게 한 세션. 기록이 나중에 파기돼도 받은 뱃지는 남음 (가정 A-D3) |
| `caution_item` | `disposal_record` | 1:N (NULL 허용) | SET NULL | 품목 목록이 바뀌어도 기록은 남음 |
| `badge` | `user_badge` | 1:N | RESTRICT | 뱃지 종류는 끄기만 함 |
| `campus` | ~~`collection_schedule`~~ | — | — | **폐기 (2026-10-09)** — T-15 폐기로 관계 없음 |
| `waste_category` | ~~`collection_schedule`~~ | — | — | **폐기 (2026-10-09)** — T-15 폐기로 관계 없음 |

> **원칙** — "사람의 활동 기록"은 **웬만하면 물리적으로 지우지 않습니다**(RESTRICT + 논리 삭제). "기준정보에 딸린 부속"만 함께 지웁니다(CASCADE). 과제 채점·사용성 테스트 도중 기록이 사라지는 사고를 막기 위한 선택입니다.

### 4.2 인덱스 정책

> 인덱스는 **공짜가 아닙니다.** 조회는 빨라지지만 저장할 때마다 함께 갱신해야 합니다. 그래서 **실제로 자주 쓰는 조회 패턴에만** 겁니다. 아래 "왜" 칸이 그 근거입니다.

| # | 대상 표 | 인덱스 (칸 조합) | 종류 | 왜 필요한가 (어느 기능이 쓰나) |
|:--:|---|---|:--:|---|
| IX-01 | `app_user` | (`device_uuid`) | UNIQUE | **모든 API 요청마다** 기기 식별자로 사용자를 찾음. 가장 자주 쓰이는 조회 |
| IX-02 | `app_user` | (`nickname`) | UNIQUE | 별명 중복 방지 |
| IX-03 | `disposal_record` | (`client_session_id`) | UNIQUE | FR-06 중복 적립 차단(멱등). **구조로 막는 핵심 인덱스** |
| IX-04 | `disposal_record` | (`user_id`, `disposed_at` DESC) WHERE `deleted_at IS NULL` | 부분 | **FR-09 내 기록 최신순 20건씩** 조회. 이 서비스에서 가장 자주 도는 목록 질의 |
| IX-05 | `disposal_record` | (`user_id`, `category_code`, `disposed_at` DESC) | 복합 | FR-09 분류별 걸러내기 + 월간 통계 |
| IX-06 | `disposal_record` | (`user_id`, `caution_level`) WHERE `caution_level <> 'NONE'` | 부분 | FR-09 "주의 품목만 보기" (v1.4: `CAUTION_COUNT` 뱃지 판정은 유효 세션만 세야 하므로 IX-08로 옮김) |
| IX-07 | `point_ledger` | (`record_id`) | UNIQUE | 한 기록당 1회 적립 강제 |
| IX-08 | `point_ledger` | (`user_id`, `earned_date`) | 복합 | FR-06 **하루 적립 상한(20세션)** 판정 (가정 A-D8) + (v1.4) FR-07 뱃지 판정(일주일 지킴이 날짜 수·주의 헌터 건수·7종 마스터)과 07 EP-16 "이번 주 내 배출 횟수" |
| IX-09 | `point_ledger` | (`created_at`) | 단일 | FR-07 주간 집계 배치가 "이번 주 것"만 훑을 때 |
| IX-10 | `weekly_ranking` | (`week_key`, `building_id`, `user_id`) | UNIQUE | 같은 주·건물·사람이 두 줄 생기지 않게 |
| IX-11 | `weekly_ranking` | (`week_key`, `building_id`, `rank_no`) | 복합 | FR-07 **상위 10명 + 내 순위** 조회 |
| IX-12 | `user_badge` | (`user_id`, `badge_code`) | UNIQUE | 같은 뱃지 중복 지급 방지 |
| IX-13 | `building_rule` | (`building_id`, `category_code`, `effective_from` DESC) | 복합 | FR-08 "우리 건물·이 분류의 현재 유효 규정" 찾기 |
| IX-14 | `building` | (`building_code`) | UNIQUE | API가 건물 코드로 조회 |
| IX-15 | `ai_model_release` | (`is_current`) WHERE `is_current = true` | 부분 UNIQUE | 현재 배포 버전이 **항상 1개**임을 구조로 보장 |
| IX-16 | `point_ledger` | (`user_id`, `valid_seq`) | UNIQUE | **(v1.4)** 같은 사람에게 같은 유효 순번은 1번만 → **레벨업 1회성(NFR-30)을 구조로 보장**. 누적 횟수(최댓값)도 이 인덱스에서 1건만 읽어 계산 (§3.8) |
| IX-17 | `user_badge` | (`record_id`) | 단일 | **(v1.4)** EP-12 재전송 응답·FR-09 기록 목록에서 "이 세션으로 받은 뱃지" 찾기 |
| ~~IX-18~~ | ~~`collection_schedule`~~ | — | — | **폐기 (2026-10-09)** — T-15 폐기로 만들지 않음. 번호는 다시 쓰지 않음 |

**인덱스를 일부러 걸지 않은 곳**

| 대상 | 왜 안 걸었나 |
|---|---|
| `waste_category`, `campus`, `badge` | 줄이 7개·1개·5개뿐. 전부 훑어도 순식간이며 인덱스가 오히려 손해 |
| `disposal_guide`, `guide_step`, `caution_item` | 줄 수가 수십 건 수준이고, 앱 시작 시 한 번 통째로 내려받아 기기에 보관(FR-08 처리 2)하므로 서버 조회 빈도가 낮음 |
| `disposal_record.inference_ms` | 성능 측정용 값일 뿐 조회 조건으로 쓰지 않음 |

### 4.3 성능·정합성 보장 장치

| 장치 | 내용 | 지키는 요구 |
|---|---|---|
| **멱등 저장** | `POST /records`는 `client_session_id`로 중복을 걸러 **같은 요청이 여러 번 와도 1건**만 저장 (IX-03) | FR-06 "연타·새로고침 중복 적립 없음" |
| **한 묶음 처리(트랜잭션)** | 배출기록 저장 + 포인트 적립 + 누적점수 갱신 + (v1.4) 유효 순번(`valid_seq`) 부여·레벨업 판정 + 뱃지 판정을 **한 번에 성공하거나 한 번에 취소**. 단 뱃지 판정 조회만 실패하면 뱃지만 보류하고 나머지는 확정 (03 FR-07 예외 — 다음 배출 때 지급) | FR-06·FR-07 정합성 |
| **미리 더해 둔 합계** | `app_user.total_points`로 매번 장부를 합산하지 않음. 단 정답은 `point_ledger`이며 **하루 1회 대조 검사** (내부 계산용). (v1.4) 누적 유효 배출 횟수는 미리 더해 두지 않고 IX-16에서 최댓값을 읽음 — 대조할 사본이 늘지 않음 | NFR-07 서버 응답 1초 이내 |
| **집계 표 분리** | 랭킹은 `weekly_ranking`에 미리 계산(5분 주기) | NFR-07 + FR-07 "5분 전 기준" 표시 |
| **논리 삭제** | 사용자 기록 삭제는 `deleted_at` 표시만. 조회 인덱스(IX-04)에 `WHERE deleted_at IS NULL`을 넣어 지워진 줄은 아예 훑지 않음 | 가정 A-D3 + 조회 성능 |
| **오프라인 지연 전송** | `disposed_at`(실제 배출 시각)과 `created_at`(서버 도착 시각)을 따로 저장 | FR-06 예외 "네트워크 끊김" · NFR-09 오프라인 동작 |
| **(v1.4) 사용자 단위 줄 세우기** | EP-12 처리 첫 단계에서 그 사용자의 `app_user` 줄을 잠가(SELECT … FOR UPDATE) 같은 사람의 세션을 **하나씩 차례로** 처리. 하루 상한 판정과 `valid_seq` 부여가 동시에 꼬이지 않음. 그래도 순번이 겹치면 IX-16이 거부 → 묶음 취소 후 1회 다시 시도 | FR-06 하루 상한 · NFR-30 |
| **(v1.4) 재전송 응답 복원** | 같은 `client_session_id`가 다시 오면 아무것도 새로 쓰지 않고, 그 세션의 `valid_seq`(레벨·남은 횟수·레벨업 여부)와 `user_badge.record_id`(새 뱃지)로 **처음과 같은 응답**을 다시 만듦 (07 EP-12) | FR-06 예외(연타·재전송) · NFR-30 |

---

## 5. 개인정보 관점 점검 (NFR-19~NFR-24)

### 5.1 이 모델이 저장하는 개인정보

| 항목 | 개인정보인가 | 판단 |
|---|:--:|---|
| `device_uuid` (기기 식별자) | **간접 식별 가능** | 그 자체로 누구인지 알 수 없지만, 같은 사람의 행동을 이어 붙일 수 있으므로 **가명정보에 준해 취급**합니다. 상세 취급 기준은 09 문서 |
| `nickname` (별명) | 아니오 | 서버 자동 생성. 실명 아님 (NFR-22) |
| `building_id` (소속 건물) | 아니오 | 건물 단위라 개인 특정 불가. 단 **참여자 5명 미만이면 랭킹을 숨김**(FR-07 예외, 09 T-08로 3명→5명 상향)으로 역추적 방지 |
| 배출 기록의 시각·분류 | 아니오 | 물건 종류와 시각일 뿐 |

### 5.2 저장하지 않는 것 (칸 자체를 만들지 않음)

| 저장 안 하는 것 | 근거 | 이 모델에서의 확인 |
|---|:--:|---|
| **촬영 사진 원본·축소본·파일 주소** | 02 기획서 5.4·7.2 / NFR-19·NFR-20 | 14개 표(v1.8, T-15 폐기) 어디에도 이미지 관련 칸이 **0개**. `disposal_record`에 남는 것은 판정 결과(코드·숫자)뿐 |
| **이름·학번·전화번호·이메일** | 7.2 / NFR-21 | `app_user`에 해당 칸 **0개** |
| **위치(GPS) 좌표** | 03 기능명세서 5.2 | 어느 표에도 좌표 칸 없음. 건물은 사용자가 직접 고른 `building_id`만. |
| **비밀번호·인증 토큰 원문** | 회원가입 자체가 없음 (가정 A-D1) | `app_user`에 비밀번호 칸 **0개** |

> **이 문서에서 가장 중요한 확인 사항입니다.** 03 기능명세서 NFR-21의 검증 방법이 "06 데이터모델에 해당 항목이 없는지 확인"이었고, **없음을 여기서 확인했습니다.**

> **09 보안·개인정보 문서 역정합(T-07)** — 07 API명세서가 어뷰징 방지를 위해 "IP당 시간당 10건" 속도 제한을 제안했는데, 이 IP는 **위 표의 "저장 안 하는 것"과는 다른 성격**입니다. IP는 위 15개 DB 표(v1.6) 어디에도 칸을 만들지 않고, **호스팅·CDN의 기본 접근 로그와 메모리상 속도제한 계산에만 일시적으로(최대 3개월)** 남습니다. 즉 이 데이터 모델(DB)에는 여전히 IP 칸이 없다는 원칙은 그대로 유지되며, 상세 근거·보존 기간·목적 제한은 09 보안·개인정보 문서 §4.2 P-6를 따릅니다.

### 5.3 09 보안·개인정보 설계서로 넘기는 것

| 넘기는 것 | 이유 |
|---|---|
| 식별자 방식 최종 확정 (가정 A-D1) | 본 문서는 가정일 뿐, 확정 권한은 09 |
| 보존 기간 (기록을 언제까지 두는가) | `deleted_at`·`last_seen_at` 칸은 만들어 뒀으나 "몇 개월 뒤 파기"인지는 09에서 정함 |
| 파기 절차 (논리 삭제 → 물리 삭제 전환 시점) | 가정 A-D3의 후속 |
| 접근 통제 (누가 데이터베이스를 볼 수 있는가) | 09 소관 |
| 동의 절차 (익명 식별자 생성 시 고지 문구) | 09 소관 |

---

## 6. FR ↔ 표 대응 점검

> 03 기능명세서 FR-01~FR-11이 **데이터 관점에서 빠짐없이 지원되는지** 확인하는 표입니다. (v1.8: FR-10은 2026-10-09 폐기)

| FR | 기능 | 필요한 표 | 지원 | 비고 |
|:--:|---|---|:--:|---|
| FR-01 | 사진 촬영·업로드 | (없음) | ✅ | **서버 표가 필요 없는 것이 정상.** 사진은 기기 밖으로 안 나감 (NFR-19) |
| FR-02 | 7종 자동 분류 | `waste_category`, `ai_model_release` | ✅ | 분류 기준·모델 배포 정보만 서버에. 판정 자체는 기기 |
| FR-03 | 배출 방법 안내 | `disposal_guide`, `guide_step`, `waste_category` | ✅ | 분류명·행동 단계·이유 3덩어리 전부 저장 |
| FR-04 | "주의" 경고·이유 | `caution_item` | ✅ | 오해/실제/이유/안전안내/되묻기 문구 모두 칸 있음. (v1.6) **이유 복습 카드(SCR-08 ⑤)** 는 같은 `reason_text` 재사용 — 새 칸 0 (가정 A-D16) |
| FR-05 | 신뢰도·재촬영 | `disposal_record`(`confidence_pct`·`confidence_band`·`second_*`·`decision_source`·`retake_count`) | ✅ | 3구간·2순위·수동선택·재촬영 횟수 모두 기록 |
| FR-06 | 배출 기록·레벨 진행 | `point_ledger`(`valid_seq`·내부 점수), `app_user.total_points`(내부), `disposal_record.client_session_id`, 레벨표 설정값(§3.8) | ✅ | 중복 차단(IX-03·IX-07), 상한 판정(IX-08), (v1.4) 누적 횟수·레벨·레벨업 1회성(IX-16), 최고 레벨 이후 레벨업 없음(§3.8) |
| FR-07 | 주간 랭킹·뱃지 | `weekly_ranking`, `badge`(5종 카탈로그), `user_badge`(`record_id`), `point_ledger`, `building` | ✅ | 주 경계·동점 처리·참여자 수·집계 시각 칸 있음. (v1.4) 뱃지 5종 판정 데이터 점검 §6.2. (v1.6) 주 경계 월 00:00 ~ 일 24:00·참여자 정의·새벽 배출의 주 판정 §3.7 |
| FR-08 | 기숙사 규정 | `building_rule`, `building`, `campus` | ✅ | 적용일·종료일·출처 라벨로 FR-08 예외 4종 모두 처리 |
| FR-09 | 내 배출 기록 | `disposal_record`, `point_ledger`, `disposal_guide.revision` | ✅ | 최신순·조건 걸러내기(IX-04~06), "그때 안내 다시 보기"(`guide_revision`), (v1.4) 그 배출로 생긴 레벨업(`valid_seq`)·새 뱃지(`user_badge.record_id`, IX-17) |
| ~~FR-10~~ | ~~수거 요일·배출 시간 안내~~ — **폐기 (2026-10-09)** | — (T-15 폐기) | — | 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음 |
| FR-11 | **(v1.7)** 기기 등록·식별·초기화 (03 v1.5에서 번호 확정, 상세는 09 확정 후) | `app_user`(`device_uuid`·`building_id`) | ✅ | 익명 기기 식별자(A-D1)·건물 선택 칸 있음. 03 FR-11 상세가 나오면 초기화(기록 끊기) 처리 칸을 다시 확인 |

**FR-01~FR-09·FR-11 전부 데이터 관점 지원 확인 — 누락 0건(FR-10 폐기).** (FR-11은 번호 확정 기준, 03 상세 작성 후 재확인)

### 6.1 03 기능명세서 D-1~D-11 전환 점검

| D 번호 | D-1 | D-2 | D-3 | D-4 | D-5 | D-6 | D-7 | D-8 | D-9 | D-10 | D-11 (폐기) |
|---|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 대응 표 | T-01 | T-02 | T-03 | T-04·13 | T-05 | T-06 | T-07·08 | T-09 | T-10·11·12 | T-14 | ~~T-15~~ |
| 전환 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | 폐기 (2026-10-09) |

**유효 정보 묶음 10개(D-1~D-10) 전부 표로 전환 완료 (14개 표).** v1.6에서 03 D-11 → T-15를 추가했으나 2026-10-09 D-11·T-15 모두 폐기.

### 6.2 (v1.4) 뱃지 5종 · 레벨 판정 데이터 점검

| 판정 대상 | 쓰는 데이터 (기존 / v1.4 추가) | 충분한가 |
|---|---|:--:|
| 현재 레벨·다음 레벨까지 남은 횟수·최고 레벨 여부 | `point_ledger.valid_seq`(추가) + 레벨표 설정값(§3.8) | ✅ |
| 레벨업 1회성 (NFR-30) | IX-16 고유키 (추가) | ✅ |
| 첫 걸음 · 5번의 약속 | 이번 세션 `valid_seq` | ✅ |
| 일주일 지킴이 (최근 7일 중 5일 이상) | `point_ledger.earned_date` (기존) — `disposal_record.disposed_at`만으로도 날짜는 충분 (§3.6 점검표) | ✅ |
| 주의 헌터 (10회) | `point_ledger.point_reason = 'CAUTION_BONUS'` (기존) | ✅ |
| 7종 마스터 | `point_ledger` ↔ `disposal_record.category_code` (기존) | ✅ |
| 뱃지 1회성 (NFR-30) | `user_badge` UK(`user_id`, `badge_code`) (기존) | ✅ |
| 재전송 시 같은 새 뱃지 목록 | `user_badge.record_id` (추가) | ✅ |

**새 표 0개 · 활동 표 추가 칸 2개(`point_ledger.valid_seq`, `user_badge.record_id`) · 기준정보 표 추가 칸 3개(`badge.badge_kind`·`condition_window_days`·`display_order`).**

---

## 7. 이 문서 자체 점검 (문서정의 13종 §3 기준)

| 필수 목차 | 위치 | 상태 |
|---|:--:|:--:|
| **ERD** | 1장 (텍스트 다이어그램 + Mermaid) | ✅ |
| **표(테이블) 정의서 / 데이터 사전** | 2장 (T-01~T-14, 14개 표 전 컬럼 — v1.6 T-15 추가, v1.8 T-15 폐기) | ✅ |
| **공통코드·상태값** | 3장 (분류코드·신뢰도구간·경고등급·판정출처·점수사유·뱃지조건/종류·주키·레벨코드 — 8종. v1.6의 수거 규칙 코드(§3.9)는 v1.8 폐기) | ✅ |
| **관계·인덱스 정책** | 4장 (관계 16건(폐기 2건 포함) + 인덱스 18건(IX-18 폐기 포함) + 정합성 장치 8건) | ✅ |
| 메타 표 (맨 위) | 문서 상단 | ✅ |
| 변경이력 표 (맨 아래) | 문서 하단 | ✅ |

### 7.1 다음 문서로 이어지는 것

| 이 문서의 내용 | 이어받는 문서 |
|---|---|
| 표 구조·컬럼 이름·공통코드 | **07 API명세서** — 요청·응답 항목 이름을 그대로 사용 |
| 가정 A-D1(익명 기기 식별자)·A-D3(삭제 정책) | **09 보안·개인정보 설계서** — 확정 |
| 인덱스·집계 전략 | **08 아키텍처+ADR** — 데이터베이스 선택 근거(ADR) |
| 제약조건(중복 적립 차단 등) | **10 테스트·QA 전략서** — 시험 항목으로 전환 |
| §3.7 주 경계 (T-15 시드·§3.9 판정 규칙은 2026-10-09 폐기) | **10 테스트·QA**(주간 초기화 시험) |

---

## 변경이력

| 일자 | 버전 | 변경 내용 |
|------|------|----------|
| 2026-09-21 | v1.0 | 신규 작성 — 03 기능명세서 5장 데이터 묶음 D-1~D-10을 14개 표(T-01~T-14)로 전환. ERD 2종(텍스트 다이어그램·Mermaid), 표 정의서 전 컬럼 자료형·필수·키·설명, 공통코드 7종(분류·신뢰도구간·경고등급·판정출처·점수사유·뱃지조건·주키), 관계 13건·인덱스 15건·정합성 장치 6건 작성. 사용자 식별을 **익명 기기 식별자(가정 A-D1)** 로 두고 가정 8건(A-D1~A-D8)을 §0에 명시. 사진·이름·학번·GPS 칸을 **의도적으로 만들지 않았음**을 §5.2에서 확인(NFR-19~NFR-21). FR-01~FR-09 데이터 지원 점검 누락 0건. |
| 2026-09-23 | v1.1 | **역정합(09 보안·개인정보 T-07 반영)** — 07 API명세서의 IP 기반 속도 제한 제안이 이 문서의 "위치 정보 미수집" 원칙과 어긋나 보이는 점을 09 문서가 지적. §5.2에 "IP는 DB 표에 칸을 두지 않고 호스팅 접근 로그에만 최대 3개월 남는다"는 설명을 추가해 DB 무칸 원칙은 유지하면서 09 §4.2 P-6와 정합시킴. |
| 2026-09-28 | v1.2 | **역정합(09 보안·개인정보 T-08, 01 INDEX+RTM GAP-08 반영)** — `participant_count`·`building_id` 설명의 랭킹 숨김 기준을 참여자 3명 미만 → 5명 미만으로 수정, 03·04·05·07과 정합. |
| 2026-09-28 | v1.3 | **역정합(01 INDEX+RTM GAP-12 반영)** — §0.1 "확정 주체" 설명을 "확정 예정"에서 "09에서 조건부 승인으로 확정됨"으로 갱신하고, 이를 실행할 03 FR-10이 아직 신설되지 않았음을 명시(GAP-10). |
| 2026-10-03 | v1.4 | **기능 개편(성취 중심 레벨·뱃지)** — 역정합이 아니라 기능 개편(근거: 03 기능명세서 v1.2 3.8절·FR-06·FR-07·NFR-29·NFR-30, 02 기획서 v1.3). **새 표 0개.** **메타** 근거 문서 추가 / **용어** 파생 값·유효 배출 세션·NFR-29/30 추가, 멱등 설명 보강 / **§0.1** FR 표기·한계 문구 정합 / **§0.2** A-D3에 레벨 횟수·뱃지 미회수 추가, A-D8 보강, A-D9(레벨=파생 값, 레벨표=설정값)·A-D10(유효 배출 세션 정의)·A-D11(`earned_date`=배출일의 한국 날짜) 신설 / **§0.3 신설** 누적 횟수 저장 방식 3안 비교(매번 세기·사용자 합계 칸·장부 순번) → 장부 순번 채택 / **§1** 그림 주석·Mermaid·표 목록 갱신 / **T-01** `total_points` 내부 계산용(NFR-29) 명시, 누적 횟수·레벨 칸을 두지 않는 이유 / **T-03** 내부 계산용 명시, `valid_seq` 칸·UK 추가, `earned_date` 명확화 / **T-04** 설명 추가, `record_id` 칸 추가 / **T-13** 뱃지 카탈로그 5종으로 교체(첫 걸음·5번의 약속·일주일 지킴이·주의 헌터·7종 마스터), `badge_kind`·`condition_window_days`·`display_order` 칸 추가, "누적 500점" 삭제, 구 코드→새 코드 대응 / **§3.5** 내부 계산용·상한 초과 시 레벨 미반영 / **§3.6** 뱃지 조건 코드 교체(`VALID_COUNT`·`ACTIVE_DAYS`·`CAUTION_COUNT`·`ALL_CATEGORY`; `STREAK_DAYS`·`TOTAL_POINTS` 삭제)·뱃지 종류 코드·"일주일 지킴이" 데이터 점검 / **§3.8 신설** 레벨 코드·계산 규칙 / **§4** 관계 1건·인덱스 2건(IX-16·IX-17)·정합성 장치 2건 추가, IX-06·IX-08 용도 갱신 / **§6** FR-06·07·09 대응 갱신, §6.2 뱃지·레벨 판정 데이터 점검 신설 / **§7** 개수 갱신. 랭킹 5명 미만·IP 속도 제한·인증 확정 등 기존 역정합 내용과 별명 규칙(GAP-10)은 변경하지 않음. |
| 2026-10-04 | v1.5 | **기숙사 5곳 확정(국립순천대)** — 사용자 확인 사실 반영. **T-11 `building`** 예시 건물명 `제1생활관` → `진리관`, 예시 `building_id` 3 → 1, **초기 데이터(시드) 5행** 명시(DORM-A 진리관 · DORM-B 웅지관 · DORM-C 청운관 · DORM-D 향림관 · DORM-E 창조관), 표시 전용 선택 칸 **`note`(varchar(40), NULL 허용)** 추가(웅지관만 "남녀 함께 쓰는 기숙사", 순위·권한 판정에 안 씀), 건물 5개 고정의 영향 점검(인덱스 추가 불필요·건물별 5명 기준 숨김 가능성) 추가 / **T-10** `source_label` 예시 `OO관 2026-09 기준` → `진리관 2026-09 기준`, 예시 `building_id` 3 → 1 / **§0.2** 가정 A-D12(근거: 사용자 확인 + 04 제안) 신설 / **§1.2** Mermaid `BUILDING`에 `note` 추가. 새 표 0개 · 인덱스 변경 0건. 다른 건물의 성별 구분은 확인되지 않아 적지 않음. |
| 2026-10-07 | v1.6 | **팀 결정(2026-10-07)·03 v1.4(FR-10·D-11·NFR-31) 반영 — FR-10 수거 요일·배출 시간 안내(근거 기획서 S-10, SCR-16) · FR-04 이유 복습 카드(SCR-08 ⑤) · 주간 경계** — **새 표 1개(T-15 `collection_schedule`)**, 기존 표 칸 변경 0개. **메타** 근거(팀 결정·순천시청 원문 2건·목업 v1.7) / **용어** 수거 요일·내놓는 밤·해 진 뒤·이유 복습 카드 / **§0.1** 기기 등록 FR 표기 정정(FR-10 번호는 수거 요일에 배정됨, GAP-10→GAP-01) / **§0.2** 가정 A-D13(캠퍼스 단위 1벌 공유)·A-D14(판정은 앱·기기 로컬 시간(03 NFR-31), 서버는 규칙 원본만)·A-D15(해 지는 시각 미저장)·A-D16(이유 카드 = `caution_item.reason_text` 재사용)·A-D17(주 = 월 00:00 ~ 일 24:00, 새벽 배출은 달력 날짜, 참여자 정의) / **§0.4 신설** 저장 위치 3안 비교 → 새 표 채택 / **§1** 그림·Mermaid·표 목록에 T-15 / **T-05** 참여자 정의·주 경계 / **T-09** 이유 복습 카드 재사용 / **T-10** 요일 규칙은 T-15에 둔다는 주석 / **T-15 신설** 칸 18개·제약·시드 7행(순천시청 원문 그대로, 음식물 `UNCONFIRMED`, 고철 확인 필요) / **§3.7** 경계 사례표 / **§3.9 신설** 수거 규칙 코드·요일 번호·판정 규칙(00:00~02:59 전날 밤 연장, 03:00 경계) / **§4** 관계 2건·IX-18 / **§5.2** 표 수 15, 판정 결과 미저장 / **§6** FR-04·07 보강, FR-10 행 추가, 03 D-11 → T-15(§6.1 D-11 열) / **§7** 개수 갱신. |
| 2026-10-07 | v1.7 | **번호·기준 확정 반영(근거: 03 기능명세서 v1.5, 메인 세션 결정)** — **§0.1** 확정 주체의 "새 번호(번호 미정)"를 **FR-11 기기 등록·식별·초기화**로 확정 / **§6** FR 지원 표에 FR-11 행 추가 / **메타·A-D14·§2 주간 정리·§3.9 판정 규칙** 날짜·시각 기준을 "기기 로컬 시간" → **한국 시간(Asia/Seoul, 기기 설정과 무관)** 으로(03 NFR-31 변경에 맞춤). 표·칸 변경 0개. 2026-10-06 이전 변경이력은 당시 기록이라 그대로 둠. |
| 2026-10-09 | v1.8 | **T-15 폐기(팀 결정 2026-10-09, 근거: 03 기능명세서 v1.6 FR-10·D-11 폐기)** — 이유: 기숙사 분리수거장은 상시 배출 가능 → 학생에게 수거 요일 안내가 필요 없음. 번호는 바꾸지 않음. **메타·용어** 수거 요일·내놓는 밤·해 진 뒤 삭제 / **가정** A-D13~A-D15 폐기, A-D17(주 경계)은 유지하고 FR-10 언급만 삭제 / **§0.4** 폐기 / **1장** ERD·Mermaid에서 `collection_schedule` 삭제, 표 목록 T-15 폐기(활성 14개) / **T-15** 상세·시드 7행을 폐기 안내로 대체(표를 만들지 않음) / **§3.7** 새벽 배출 행 정리 / **§3.9** 수거 규칙 코드·판정 규칙 폐기 / **§4** 관계 2건·IX-18 폐기 / **§5.2** 수거 관련 행 정리 / **§6·6.1·7장** FR-10·D-11 폐기, 표 15 → 14개. |
