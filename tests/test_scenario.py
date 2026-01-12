# tests/test_scenario.py
import pytest
import queue
from pathlib import Path
from unittest.mock import patch, MagicMock
from app.worker import RenamerWorker
from app.types import EventType

@pytest.fixture
def mock_source_dir(tmp_path):
    # 테스트 구조 생성
    # Source/
    #  ├── a.jpg (Model Match, UNKNOWN exists)
    #  ├── b.jpg (Model Match, NO UNKNOWN)
    #  ├── c.jpg (Model Mismatch)
    #  └── sub/
    #       └── d.jpeg (Model Match, UNKNOWN exists)
    
    src = tmp_path / "source"
    src.mkdir()
    (src / "a_UNKNOWN.jpg").touch()
    (src / "b.jpg").touch()
    (src / "c_UNKNOWN.jpg").touch()
    sub = src / "sub"
    sub.mkdir()
    (sub / "d_UNKNOWN.jpeg").touch()
    
    return src

def test_full_scenario(mock_source_dir):
    event_queue = queue.Queue()
    worker = RenamerWorker(mock_source_dir, event_queue)
    
    # Mocking external factors
    def mock_read_model(path):
        name = path.name
        if "a_" in name or "b.jpg" in name or "d_" in name:
            return "PENTAX K10D"
        return "Canon"

    with patch("app.worker.read_camera_model", side_effect=mock_read_model), \
         patch("app.worker.setup_loggers"): # 로그 파일 생성 방지
        
        # 워커 실행 (동기적으로 run 호출)
        worker.run()
        
    # 결과 수집
    events = []
    while not event_queue.empty():
        events.append(event_queue.get())
        
    done_event = next(e for e in events if e.type == EventType.DONE)
    stats = done_event.stats
    
    # 통계 검증
    # a_UNKNOWN.jpg (Success)
    # b.jpg (Pass - No Token)
    # c_UNKNOWN.jpg (Pass - Model Mismatch)
    # sub/d_UNKNOWN.jpeg (Success)
    
    assert stats.total_files == 4
    assert stats.success_count == 2
    assert stats.pass_model_mismatch == 1
    assert stats.pass_no_token == 1
    
    # 파일 생태계 검증
    result_dir = mock_source_dir / "result"
    original_dir = mock_source_dir / "original"
    
    assert (result_dir / "a_PENTAX-K10D.jpg").exists()
    assert (result_dir / "sub" / "d_PENTAX-K10D.jpeg").exists()
    assert (original_dir / "a_UNKNOWN.jpg").exists()
    assert (original_dir / "sub" / "d_UNKNOWN.jpeg").exists()
    
    # 원본 위치에서 사라졌는지 확인
    assert not (mock_source_dir / "a_UNKNOWN.jpg").exists()
