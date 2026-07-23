@echo off
REM MiMo Vision MCP Server - LobeHub 启动脚本
REM 此脚本设置环境变量并启动 MCP 服务器

REM 设置 API Key（从环境变量或 .env 文件读取）
if "%MIMO_API_KEY%"=="" (
    if exist "%~dp0.env" (
        for /f "tokens=1,* delims==" %%a in (%~dp0.env) do (
            if "%%a"=="MIMO_API_KEY" set MIMO_API_KEY=%%b
        )
    )
)

if "%MIMO_API_KEY%"=="" (
    echo [ERROR] MIMO_API_KEY not set
    echo Please set MIMO_API_KEY environment variable or create .env file
    exit /b 1
)

REM 启动 MCP Server（stdio 模式）
python "%~dp0server.py"
