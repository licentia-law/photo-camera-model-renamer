# app/scanner.py
import os
from pathlib import Path
from typing import List

def scan_files(source_root: Path) -> List[Path]:
    """
    SourceRoot 하위의 모든 .jpg / .jpeg 파일을 재귀적으로 탐색합니다.
    
    규칙:
    - 대소문자 무시 (.JPG, .jpeg 등)
    - result/, original/ 폴더는 탐색에서 제외해야 함 (CRG 6장)
    - SourceRoot 기준 상대 경로 문자열로 오름차순 정렬하여 결정성 보장 (CRG 5장)
    
    Returns:
        List[Path]: 정렬된 파일 절대 경로 리스트
    """
    target_extensions = {".jpg", ".jpeg"}
    exclude_dirs = {"result", "original"}
    
    collected_files: List[Path] = []
    
    # os.walk를 사용하여 디렉터리를 탐색하며, 제외할 폴더를 스킵합니다.
    for root, dirs, files in os.walk(source_root):
        # root가 source_root인 경우에만 result, original 폴더를 제외합니다.
        # (하위 폴더에 있는 동일 이름의 폴더는 제외하지 않도록 설정 가능하나, 
        #  PRD상 SourceRoot 하위의 특정 폴더를 의미하므로 아래와 같이 처리)
        rel_root = Path(root).relative_to(source_root)
        
        # 깊이가 0인 경우(루트)에만 특정 폴더 제외 (CRG 6장 기준)
        if rel_root == Path("."):
            dirs[:] = [d for d in dirs if d.lower() not in exclude_dirs]
            
        for file in files:
            file_path = Path(root) / file
            if file_path.suffix.lower() in target_extensions:
                collected_files.append(file_path)
    
    # 상대 경로를 기준으로 정렬하여 결정성 확보
    collected_files.sort(key=lambda p: str(p.relative_to(source_root)))
    
    return collected_files
