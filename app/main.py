# app/main.py
import sys
import os

# 모듈 경로 설정 (필요 시)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ui import create_app

def main():
    """
    애플리케이션 진입점
    """
    create_app()

if __name__ == "__main__":
    main()
