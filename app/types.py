# app/types.py
from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional

# 이벤트 타입 정의 (UI 업데이트용)
class EventType(Enum):
    LOG = auto()        # 단순 로그 메시지
    PROGRESS = auto()   # 진행률 업데이트 (processed, total)
    DONE = auto()       # 작업 완료
    ERROR_UI = auto()   # UI에 표시할 치명적이지 않은 오류

# 작업 결과 통계
@dataclass
class ScanStats:
    total_files: int = 0
    processed_count: int = 0
    success_count: int = 0
    pass_model_mismatch: int = 0 # 모델 불일치
    pass_no_token: int = 0       # UNKNOWN 토큰 없음
    error_count: int = 0

# 워커 -> UI 이벤트 전달용 데이터
@dataclass
class WorkerEvent:
    type: EventType
    message: Optional[str] = None
    progress: Optional[tuple[int, int]] = None  # (current, total)
    stats: Optional[ScanStats] = None
