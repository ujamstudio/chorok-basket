@echo off
REM ── 초록바구니 실행 스크립트 (Windows) ──────────────────
REM 1) 가상환경이 없으면 만들고 streamlit 설치
REM 2) 앱 실행

cd /d "%~dp0"

if not exist ".venv\" (
    echo [초록바구니] 가상환경을 생성합니다...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    echo [초록바구니] 패키지를 설치합니다...
    python -m pip install --upgrade pip
    pip install -r requirements.txt
) else (
    call .venv\Scripts\activate.bat
)

echo [초록바구니] 앱을 실행합니다... (종료: Ctrl+C)
streamlit run app.py
