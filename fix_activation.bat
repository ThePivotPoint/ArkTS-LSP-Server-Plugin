@echo off
chcp 65001 >nul
echo 🚀 Windows环境下ArkTS插件激活修复
echo ================================================
echo.

echo 📋 步骤1: 检查插件安装状态...
code --list-extensions | findstr naily
if %errorlevel% equ 0 (
    echo ✅ 插件已安装
) else (
    echo ❌ 插件未安装，请先安装插件
    pause
    exit /b 1
)

echo.
echo 📋 步骤2: 检查端口3000...
netstat -ano | findstr :3000
if %errorlevel% equ 0 (
    echo ⚠️  端口3000被占用
    echo 正在尝试结束占用进程...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :3000') do (
        echo 结束进程: %%a
        taskkill /PID %%a /F >nul 2>&1
    )
) else (
    echo ✅ 端口3000未被占用
)

echo.
echo 📋 步骤3: 提供激活步骤...
echo.
echo 🔧 请按以下步骤操作:
echo.
echo 1. 完全关闭VSCode
echo 2. 以管理员身份重新打开VSCode
echo 3. 打开一个ArkTS项目文件夹（不是单个文件）
echo 4. 在项目中打开一个.ets文件
echo 5. 等待几秒钟让插件加载
echo 6. 检查"正在运行的扩展"
echo.
echo 💡 如果仍然不显示，尝试:
echo - 按 Ctrl+Shift+P，输入 "Developer: Reload Window"
echo - 按 Ctrl+Shift+P，输入 "Developer: Show Running Extensions"
echo - 查看VSCode的输出面板中的插件日志
echo.
echo 🔍 诊断命令:
echo - 检查插件: code --list-extensions ^| findstr naily
echo - 检查端口: netstat -ano ^| findstr :3000
echo - 测试API: curl -X POST http://localhost:3000/find-definition
echo.
pause 