# app/rename_rules.py
import re
from typing import Optional

# 상수: 타겟 카메라 모델 및 토큰
TARGET_CAMERA_MODEL = "PENTAX K10D"
TOKEN_UNKNOWN = "UNKNOWN"
TOKEN_REPLACEMENT = "PENTAX-K10D"

def apply_rename_rule(original_stem: str) -> Optional[str]:
    """
    파일명(확장자 제외)에 대해 변환 규칙을 적용합니다.
    
    규칙:
    - 정확히 'UNKNOWN' 토큰(구분자 _, -, 공백 등으로 분리된)이 존재할 경우 'PENTAX-K10D'로 치환
    - 치환 대상이 존재하여 변경이 일어난 경우에만 새로운 stem 반환
    - 치환 대상이 없다면 None 반환
    """
    # 구분자(_, -, 공백) 또는 시작을 경계로 하고, 끝 또는 구분자를 lookahead로 확인
    # Lookbehind error 회피: prefix를 그룹핑하여 매치에 포함시키고 치환 시 복구
    pattern = rf"(^|[_ \-]){re.escape(TOKEN_UNKNOWN)}(?=$|[_ \-])"
    
    # \g<1>은 첫 번째 그룹(prefix)을 그대로 유지
    replacement = rf"\g<1>{TOKEN_REPLACEMENT}"
    
    new_stem, count = re.subn(pattern, replacement, original_stem)
    
    if count > 0:
        return new_stem
    return None

def check_model_match(model_name: Optional[str]) -> bool:
    """
    카메라 모델명이 타겟(PENTAX K10D)과 일치하는지 확인합니다.
    """
    if not model_name:
        return False
        
    # 모델명 정규화 (exif_reader의 normalize_model_name과 동일 로직)
    normalized_name = re.sub(r'\s+', ' ', model_name.strip())
    
    # 대소문자 구분 없이 비교할지 여부는 PRD에 명시되지 않았으나, 
    # 일반적인 상황을 고려하여 대문자 정확 일치 비교 수행
    return normalized_name == TARGET_CAMERA_MODEL
