# DTL (Development Task List)
사진 파일 **카메라(메타데이터) 기반 파일명 변환** 데스크톱 GUI 유틸리티 (Python / Windows)

- 문서 버전: v0.2
- 작성일: 2026-01-12
- 기준 문서: PRD v0.2 / CRG v0.2

---

## 0. 산출물 정의
- 실행 파일: `PhotoCameraModelRenamer.exe`
- 로그: `[SourceRoot]/result/run.log`, `[SourceRoot]/result/error.log`
- 폴더: `[SourceRoot]/original/`, `[SourceRoot]/result/` (+ 상대 경로 유지)
- 문서: `PRD.md`, `CRG.md`, `DTL.md`

---

## 1. 작업 분해(WBS)

### 1.1 프로젝트 세팅
1) 리포지토리/프로젝트 구조 생성
- `app/`, `tests/` 폴더 생성
- 가상환경/의존성 관리(requirements.txt)

2) 의존성 추가
- Pillow 설치
- 테스트 프레임워크(pytest) 추가

**완료 기준**
- 로컬에서 `python -m app.main` 실행 가능

---

### 1.2 UI(tkinter) 구현
3) 기본 UI 레이아웃 구현
- 소스 폴더 선택 버튼 + 경로 표시 Entry/Label
- 변환 시작 버튼
- 진행률 Progressbar + `%` Label + `처리/전체` Label
- 로그 Text 위젯 + Scrollbar
- 상태(ready/running/done) 관리

4) 완료 팝업 + “결과 폴더 열기” 버튼
- 완료 시 messagebox
- 버튼 클릭 시 `explorer`로 result 폴더 열기

**완료 기준**
- 폴더 선택/시작 버튼/로그창/진행률이 화면에 정상 표시
- 완료 팝업에서 result 폴더 열기 동작 확인

---

### 1.3 스레딩/이벤트(Queue) 골격
5) 워커 스레드 및 Queue 이벤트 정의
- 이벤트 타입(LOG/PROGRESS/DONE/ERROR_UI)
- UI 스레드: `after()` 폴링 루프 구현

6) 실행 중 UX 처리
- 실행 중 [변환 시작] 비활성화
- 종료 시 재활성화

**완료 기준**
- 더미 워커로도 UI 프리징 없이 로그/진행률 갱신

---

### 1.4 파일 스캔/정렬(결정성)
7) 스캐너 구현
- SourceRoot 재귀 탐색
- `.jpg`, `.jpeg` 필터(대소문자 무시)
- `result/`, `original/` 제외
- 상대 경로 기준 정렬

**완료 기준**
- 샘플 폴더에서 수집 파일 수/순서가 매 실행 동일

---

### 1.5 EXIF Model 판별
8) EXIF Reader 구현(Pillow)
- Model(0x0110) 추출
- 문자열 정규화(trim + 공백 축약)
- 실패 시 예외 throw(상위에서 error 처리)

9) PASS 조건 구현
- Model != `PENTAX K10D` → PASS(모델 불일치)

**완료 기준**
- 모델 일치/불일치가 정확히 분기됨
- EXIF 실패 케이스가 error로 집계됨

---

### 1.6 파일명 변환 규칙(UNKNOWN → PENTAX-K10D)
10) Rename Rule Engine 구현
- stem에서 `UNKNOWN` 토큰만 치환
- 치환 대상 없음 → PASS(치환 대상 없음)

**완료 기준**
- 예시 케이스가 PRD와 동일하게 동작
- 토큰 일치 규칙이 테스트로 고정됨

---

### 1.7 파일 복사/이동 + 충돌 처리
11) 상대 경로 유지 기반 목적지 경로 생성
- result/original 하위에 동일 rel_dir 생성

12) 결과 파일 생성(복사)
- 원본 → result/<rel_dir>/<new_name>.jpg

13) 원본 이동
- 원본 → original/<rel_dir>/<old_name>.jpg

14) 충돌 처리(suffix)
- result/original 각각 목적지 존재 시 suffix 1..n 적용
- 덮어쓰기 금지

**완료 기준**
- 성공 시: 원본은 original로 이동, 결과는 result에 저장
- 충돌 시에도 파일 유실/덮어쓰기 없이 처리

---

### 1.8 로깅(run.log/error.log) 및 종료 요약
15) run.log 기록 구현(한글 문장)
- 시작/진행/성공/PASS/충돌/종료요약

16) error.log 기록 구현(상세)
- ISO 시간 + full path + exception + stacktrace

17) 카운터 집계/종료 요약 출력
- total, success, pass_model_mismatch, pass_no_token, error

**완료 기준**
- 1회 실행에서 run.log/error.log 생성
- 종료 요약이 UI와 run.log에 동일하게 남음

---

### 1.9 통합(워크플로우 완성)
18) 전체 파이프라인 연결
- UI → 워커 시작
- 스캔 → 파일별 처리(판별/치환/복사/이동/로그)
- 완료 이벤트로 UI 상태 전환 + 팝업

**완료 기준**
- PRD의 사용자 흐름 1~7을 end-to-end로 통과

---

## 2. 테스트 계획(실행 중심)
### 2.1 샘플 데이터 준비
19) 테스트 폴더 구성(로컬)
- 중첩 폴더 2~3단계
- 모델 일치/불일치 섞기
- UNKNOWN 포함/미포함 섞기
- 충돌 유도(동일 결과명 2개)

### 2.2 시나리오 테스트
20) PRD 9.1 케이스 1~7 수행 및 결과 확인
- 로그/카운터/폴더 구조/프리징 여부 확인

**완료 기준**
- 모든 시나리오에서 요구 동작 확인
- 프리징 재현 불가

---

## 3. 패키징/배포
21) PyInstaller onefile 빌드 설정
- `.spec` 생성 및 반영
- hidden-import 이슈 확인(PIL 관련)

22) 실행 파일 테스트
- 빌드된 exe로 실제 폴더 처리
- 권한/경로/한글 로그 깨짐 여부 확인(인코딩: UTF-8 권장)

**완료 기준**
- Windows 10/11에서 실행 및 정상 처리
- 로그 파일이 UTF-8로 정상 기록

---

## 4. 릴리즈 체크리스트
- [ ] result/original 폴더 제외 스캔 적용
- [ ] 상대 경로 유지 검증 완료
- [ ] 충돌 처리 덮어쓰기 금지 검증 완료
- [ ] run.log/error.log 생성 및 요약 정확
- [ ] 1,000장 이상에서 UI 프리징 없음
- [ ] exe 실행/처리/결과 폴더 열기 버튼 동작 확인
