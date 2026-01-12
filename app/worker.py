# app/worker.py
import threading
import queue
from pathlib import Path
from .types import WorkerEvent, EventType, ScanStats
from .scanner import scan_files
from .exif_reader import read_camera_model
from .rename_rules import apply_rename_rule, check_model_match
from .file_ops import move_to_original, copy_to_result
from .logger import setup_loggers, log_run_message, log_error

class RenamerWorker(threading.Thread):
    def __init__(self, source_root: Path, event_queue: queue.Queue):
        super().__init__()
        self.source_root = source_root
        self.event_queue = event_queue
        self.stats = ScanStats()
        self._stop_event = threading.Event()

    def _emit(self, event_type: EventType, message: str = None, progress: tuple = None, stats: ScanStats = None):
        self.event_queue.put(WorkerEvent(type=event_type, message=message, progress=progress, stats=stats))
        # UI 로그와 파일 로그 동기화
        if message and event_type == EventType.LOG:
            log_run_message(message)

    def run(self):
        try:
            # 1. 결과 폴더 및 로그 설정
            result_dir = self.source_root / "result"
            original_dir = self.source_root / "original"
            
            setup_loggers(result_dir)
            log_run_message(f"작업 시작: SourceRoot={self.source_root}")
            
            # 2. 파일 스캔
            self._emit(EventType.LOG, "파일 스캔 중...")
            files = scan_files(self.source_root)
            self.stats.total_files = len(files)
            self._emit(EventType.PROGRESS, progress=(0, self.stats.total_files))

            for i, file_path in enumerate(files):
                if self._stop_event.is_set():
                    self._emit(EventType.LOG, "사용자에 의해 중단되었습니다.")
                    break

                # 진행률 업데이트
                self.stats.processed_count = i + 1
                self._emit(EventType.PROGRESS, progress=(self.stats.processed_count, self.stats.total_files))

                try:
                    relative_path = file_path.relative_to(self.source_root)
                    
                    # 3. EXIF 읽기 및 판단
                    model = read_camera_model(file_path)
                    
                    if not check_model_match(model):
                        self.stats.pass_model_mismatch += 1
                        self._emit(EventType.LOG, f"건너뜀(PASS): 모델 불일치 (Model={model})")
                        continue

                    # 4. 파일명 변환 규칙 적용
                    new_stem = apply_rename_rule(file_path.stem)
                    if not new_stem:
                        self.stats.pass_no_token += 1
                        self._emit(EventType.LOG, f"건너뜀(PASS): 치환 대상(UNKNOWN) 없음")
                        continue

                    # 5. 파일 이동 및 복사
                    rel_dir = relative_path.parent
                    res_path = copy_to_result(file_path, result_dir, rel_dir, new_stem)
                    orig_path = move_to_original(file_path, original_dir, rel_dir)
                    
                    self.stats.success_count += 1
                    self._emit(EventType.LOG, f"변환 완료: {file_path.name} -> {res_path.name}")

                except Exception as e:
                    self.stats.error_count += 1
                    msg = f"오류 발생: {file_path.name} ({str(e)})"
                    self._emit(EventType.LOG, msg)
                    log_error(file_path, str(e))

            # 6. 종료 요약
            summary = (f"작업 종료: 총 {self.stats.total_files}, 성공 {self.stats.success_count}, "
                       f"PASS(모델불일치) {self.stats.pass_model_mismatch}, "
                       f"PASS(치환없음) {self.stats.pass_no_token}, 오류 {self.stats.error_count}")
            self._emit(EventType.LOG, summary)
            self._emit(EventType.DONE, stats=self.stats)

        except Exception as e:
            self._emit(EventType.ERROR_UI, message=f"치명적 오류 발생: {str(e)}")
            log_error(self.source_root, f"FATAL: {str(e)}")
            
        finally:
            # 작업이 끝나면(성공이든 실패든) 로그 파일 핸들을 닫아 파일 잠금을 해제함
            from .logger import close_loggers
            close_loggers()

    def stop(self):
        self._stop_event.set()
