@echo off
echo ==========================================
echo   MiMo Vision MCP Server 安装脚本
echo ==========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未找到 Python，请先安装 Python 3.9+
    pause
    exit /b 1
)

:: 检查 API Key
if "%MIMO_API_KEY%"=="" (
    set /p MIMO_API_KEY="请输入你的 MiMo API Key: "
    if "%MIMO_API_KEY%"=="" (
        echo [错误] API Key 不能为空
        pause
        exit /b 1
    )
)

:: 安装依赖
echo.
echo [1/3] 安装 Python 依赖...
pip install -r "%~dp0requirements.txt" -q
if %errorlevel% neq 0 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)
echo      依赖安装完成 ✓

:: 写入 .env
echo.
echo [2/3] 保存配置...
echo MIMO_API_KEY=%MIMO_API_KEY%> "%~dp0.env"
echo      配置已保存 ✓

:: 测试
echo.
echo [3/3] 测试 MCP Server...
echo import sys; sys.path.insert(0, r'%~dp0'); from server import mcp; print('MCP Server 模块加载成功 ✓') | python
if %errorlevel% neq 0 (
    echo [警告] 模块加载测试失败，请检查依赖安装
)

echo.
echo ==========================================
echo   安装完成！
echo ==========================================
echo.
echo 使用方式：
echo   1. 在 Claude Code 的 MCP 配置中添加：
echo      python "%~dp0server.py"
echo.
echo   2. 或者直接运行测试：
echo      set MIMO_API_KEY=%MIMO_API_KEY%
echo      python "%~dp0server.py"
echo.
pause
