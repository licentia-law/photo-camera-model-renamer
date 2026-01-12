# app/logger.py
import logging
import traceback
from pathlib import Path
from datetime import datetime

# 싱글톤 형태의 로거 인스턴스 저장소
_RUN_LOGGER = None
_ERROR_LOGGER = None

def setup_loggers(result_dir: Path):
    """
    결과 폴더(result_dir)에 run.log / error.log를 생성하도록 로거를 설정합니다.
    """
    global _RUN_LOGGER, _ERROR_LOGGER
    
    # 이전 핸들러가 있다면 정리 (파일 잠금 해제 목적)
    close_loggers()
    
    # 디렉터리 생성 보장
    result_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. run.log 설정 (사용자 로깅용)
    _RUN_LOGGER = logging.getLogger("run_logger")
    _RUN_LOGGER.setLevel(logging.INFO)
    _RUN_LOGGER.handlers = []  # 중복 핸들러 방지
    
    run_handler = logging.FileHandler(result_dir / "run.log", encoding="utf-8")
    run_formatter = logging.Formatter('%(asctime)s %(message)s', datefmt='%Y-%m-%dT%H:%M:%S%z')
    run_handler.setFormatter(run_formatter)
    _RUN_LOGGER.addHandler(run_handler)
    
    # 2. error.log 설정 (개발자/디버깅용)
    _ERROR_LOGGER = logging.getLogger("error_logger")
    _ERROR_LOGGER.setLevel(logging.ERROR)
    _ERROR_LOGGER.handlers = []
    
    error_handler = logging.FileHandler(result_dir / "error.log", encoding="utf-8")
    # ISO 8601 형식과 유사한 포맷 지정
    error_formatter = logging.Formatter('%(asctime)s | %(message)s', datefmt='%Y-%m-%dT%H:%M:%S%z')
    error_handler.setFormatter(error_formatter)
    _ERROR_LOGGER.addHandler(error_handler)

def close_loggers():
    """
    모든 로거의 핸들러를 닫고 제거하여 파일 점유를 해제합니다.
    """
    global _RUN_LOGGER, _ERROR_LOGGER
    
    loggers = [_RUN_LOGGER, _ERROR_LOGGER]
    for logger in loggers:
        if logger:
            handlers = logger.handlers[:]
            for handler in handlers:
                handler.close()
                logger.removeHandler(handler)

def log_run_message(message: str):
    """
    run.log에 기록할 메시지 (UI 표시용과 동일)
    """
    if _RUN_LOGGER:
        _RUN_LOGGER.info(message)

def log_error(file_path: Path, error_msg: str):
    """
    error.log에 기록할 상세 오류 (파일 경로와 예외 메시지, 스택트레이스 포함)
    """
    if _ERROR_LOGGER:
        stack_trace = traceback.format_exc()
        # "시간 | 경로 | 메시지" 형식으로 기록
        # 포매터에서 시간은 이미 찍어줌
        log_content = f"{file_path} | {error_msg}\n{stack_trace}"
        _ERROR_LOGGER.error(log_content)
