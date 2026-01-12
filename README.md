# Photo Camera Model Renamer

사진 파일의 EXIF 메타데이터를 분석하여 카메라 모델 정보(특히 PENTAX K10D)에 따라 파일명을 일괄 정정하는 데스크톱 GUI 유틸리티입니다.

## 📌 개요

일부 사진 파일의 이름에 포함된 `UNKNOWN` 토큰을 실제 EXIF 메타데이터의 카메라 모델명(`PENTAX-K10D`)으로 자동 치환해 줍니다. 수천 장의 사진을 처리할 때 발생할 수 있는 휴먼 에러를 방지하고 관리 효율성을 높이기 위해 개발되었습니다.

## ✨ 주요 기능

- **EXIF 기반 자동 판별**: 사진 파일의 메타데이터를 읽어 `PENTAX K10D` 모델인 경우에만 치환 작업을 수행합니다.
- **결정적 파일명 변환**: 파일명 내의 `UNKNOWN` 토큰을 `PENTAX-K10D`로 치환합니다.
- **원본/결과 분리 저장**:
  - `original/`: 변환 전 원본 파일이 안전하게 이동 보관되는 영역
  - `result/`: 변환 규칙이 적용된 결과 파일이 저장되는 영역
  - 원본 폴더 구조(하위 폴더 포함)를 그대로 유지합니다.
- **실시간 로깅 및 리포트**:
  - 작업 진행 상황과 성공/PASS/에러 통계를 한글 문장으로 출력합니다.
  - 상세 로그 파일(`run.log`) 및 예외 상황 로그(`error.log`)를 자동 생성합니다.
- **사용자 편의성**:
  - 편리한 폴더 선택 및 결과 폴더 즉시 열기 기능을 제공합니다.
  - 멀티스레딩 구현으로 대량의 파일 처리 중에도 UI가 멈추지 않습니다.

## 🛠 기술 스택

- **Language**: Python 3.11+
- **GUI**: tkinter
- **Image Processing**: Pillow (PIL)
- **Packaging**: PyInstaller

## 📂 프로젝트 구조

```
[Root]
├── app/
│   ├── main.py          # 프로그램 진입점
│   ├── ui.py            # GUI 및 이벤트 처리
│   ├── worker.py        # 백그라운드 작업 스레드
│   ├── scanner.py       # 파일 탐색 및 필터링
│   ├── exif_reader.py   # EXIF 메타데이터 추출
│   ├── rename_rules.py  # 파일명 변환 규칙
│   ├── file_ops.py      # 파일 복사/이동/이름 충돌 처리
│   ├── logger.py        # 로그 기록 시스템
│   └── types.py         # 데이터 타입 및 상수 정의
├── docs/                # 프로젝트 기획 및 설계 문서 (PRD, CRG, DTL)
├── tests/               # 시나리오 및 단위 테스트
├── requirements.txt     # 의존성 패키지 목록
└── README.md            # 본 문서
```

## 🚀 시작하기

### 개발 환경 설치

1. 가상환경 생성 및 활성화:
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. 필수 패키지 설치:
   ```bash
   pip install -r requirements.txt
   ```

### 프로그램 실행

```bash
python -m app.main
```

### 실행 파일(.exe) 빌드

```bash
python -m PyInstaller --noconsole --onefile --name PhotoCameraModelRenamer --clean app/main.py
```

## 📝 사용 방법

1. 프로그램을 실행합니다.
2. '찾아보기...' 버튼을 클릭하여 사진이 담긴 **소스 루트 폴더**를 선택합니다.
3. '변환 시작' 버튼을 클릭합니다.
4. 작업이 완료되면 팝업창에서 '예'를 누르거나 '결과 폴더 열기' 버튼을 눌러 변환된 파일을 확인합니다.

---
*본 프로젝트는 PRD v0.2 및 CRG v0.2 표준 가이드라인을 준수합니다.*
