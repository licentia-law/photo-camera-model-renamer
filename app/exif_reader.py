# app/exif_reader.py
import re
from pathlib import Path
from typing import Optional
from PIL import Image

def normalize_model_name(model: str) -> str:
    """
    카메라 모델명을 정규화합니다.
    - 앞뒤 공백 제거
    - 연속된 공백을 단일 공백으로 축소
    """
    if not model:
        return ""
    # 앞뒤 공백 제거 및 연속 공백을 하나로 변경
    normalized = re.sub(r'\s+', ' ', model.strip())
    return normalized

def read_camera_model(file_path: Path) -> Optional[str]:
    """
    이미지 파일에서 EXIF Model(0x0110) 태그 값을 읽어오고 정규화합니다.
    
    Args:
        file_path (Path): 이미지 파일 경로
        
    Returns:
        Optional[str]: 정규화된 카메라 모델명 문자열. 없거나 실패 시 None.
    """
    try:
        with Image.open(file_path) as img:
            # EXIF 데이터 가져오기 (없으면 None 반환)
            exif_data = img._getexif()
            if not exif_data:
                return None
            
            # Model 태그(0x0110 -> 272) 값 확인
            model = exif_data.get(272)
            if model and isinstance(model, str):
                return normalize_model_name(model)
            
    except Exception:
        # 파일 열기 실패나 EXIF 손상 등의 경우 None 반환
        # 상세 로그는 상위 호출자(Worker)의 error.log 기록 로직에서 처리 권장
        return None
        
    return None
