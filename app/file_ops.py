# app/file_ops.py
import shutil
from pathlib import Path
from typing import Optional

def get_unique_path(target_path: Path) -> Path:
    """
    대상 경로가 이미 존재할 경우, suffix를 붙여 유일한 경로를 반환합니다.
    예: file.jpg -> file1.jpg -> file2.jpg
    """
    if not target_path.exists():
        return target_path
        
    stem = target_path.stem
    suffix = target_path.suffix
    parent = target_path.parent
    
    counter = 1
    while True:
        new_path = parent / f"{stem}{counter}{suffix}"
        if not new_path.exists():
            return new_path
        counter += 1

def move_to_original(src_path: Path, root_original: Path, relative_dir: Path) -> Path:
    """
    원본 파일을 original 폴더로 이동합니다.
    
    Args:
        src_path: 이동할 원본 파일 절대 경로
        root_original: original 루트 디렉터리
        relative_dir: SourceRoot 기준의 상대 디렉터리 경로
        
    Returns:
        Path: 이동된 최종 경로
    """
    dest_dir = root_original / relative_dir
    dest_dir.mkdir(parents=True, exist_ok=True)
    
    dest_path = dest_dir / src_path.name
    dest_path = get_unique_path(dest_path)
    
    shutil.move(str(src_path), str(dest_path))
    return dest_path

def copy_to_result(src_path: Path, root_result: Path, relative_dir: Path, new_stem: Optional[str] = None) -> Path:
    """
    변환된 파일을 result 폴더로 복사(저장)합니다.
    
    Args:
        src_path: 원본 파일 절대 경로 (복사 대상)
        root_result: result 루트 디렉터리
        relative_dir: SourceRoot 기준의 상대 디렉터리 경로
        new_stem: 변경할 파일명 (확장자 제외). None이면 원본 이름 유지.
        
    Returns:
        Path: 저장된 최종 경로
    """
    dest_dir = root_result / relative_dir
    dest_dir.mkdir(parents=True, exist_ok=True)
    
    final_stem = new_stem if new_stem else src_path.stem
    dest_path = dest_dir / f"{final_stem}{src_path.suffix}"
    dest_path = get_unique_path(dest_path)
    
    # shutil.copy2를 사용하여 메타데이터(수정 시간 등)를 최대한 유지
    shutil.copy2(str(src_path), str(dest_path))
    return dest_path
