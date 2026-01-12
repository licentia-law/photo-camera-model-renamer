# tests/test_file_ops.py
import pytest
from pathlib import Path
from app.file_ops import get_unique_path

def test_get_unique_path_not_exists(tmp_path):
    target = tmp_path / "test.jpg"
    assert get_unique_path(target) == target

def test_get_unique_path_exists(tmp_path):
    target = tmp_path / "test.jpg"
    target.touch()
    
    unique = get_unique_path(target)
    assert unique == tmp_path / "test1.jpg"
    
    unique.touch()
    unique2 = get_unique_path(target)
    assert unique2 == tmp_path / "test2.jpg"
