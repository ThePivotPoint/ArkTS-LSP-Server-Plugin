@echo off
chcp 65001 >nul
echo 🚀 Windows环境下ArkTS插件安装脚本
echo ================================================
echo.

echo 📋 步骤1: 检查VSCode安装...
code --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ VSCode未安装或不在PATH中
    echo 请先安装VSCode并确保code命令可用
    pause
    exit /b 1
) else (
    echo ✅ VSCode已安装
)

echo.
echo 📋 步骤2: 检查插件文件...
if not exist "vscode-naily-ets-0.1.23.vsix" (
    echo ❌ 插件文件不存在: vscode-naily-ets-0.1.23.vsix
    echo 请确保插件文件在当前目录
    pause
    exit /b 1
) else (
    echo ✅ 插件文件存在
)

echo.
echo 📋 步骤3: 卸载市场版本插件...
code --uninstall-extension nailyzero.vscode-naily-ets
echo ✅ 卸载命令已执行

echo.
echo 📋 步骤4: 安装本地版本插件...
code --install-extension vscode-naily-ets-0.1.23.vsix
if %errorlevel% equ 0 (
    echo ✅ 插件安装成功
) else (
    echo ❌ 插件安装失败
    pause
    exit /b 1
)

echo.
echo 📋 步骤5: 验证安装...
code --list-extensions | findstr naily
if %errorlevel% equ 0 (
    echo ✅ 插件已正确安装
) else (
    echo ⚠️  未找到插件，可能需要重启VSCode
)

echo.
echo 📋 步骤6: 检查端口3000...
netstat -ano | findstr :3000
if %errorlevel% equ 0 (
    echo ⚠️  端口3000被占用，可能需要结束相关进程
) else (
    echo ✅ 端口3000未被占用
)

echo.
echo 🎉 安装完成！
echo.
echo 💡 下一步操作:
echo 1. 完全关闭VSCode
echo 2. 重新打开VSCode
echo 3. 打开一个ArkTS项目
echo 4. 打开一个.ets文件
echo 5. 检查"正在运行的扩展"中是否有Naily插件
echo.
echo 🔧 如果插件不工作，请:
echo - 以管理员身份运行VSCode
echo - 检查Windows防火墙设置
echo - 查看VSCode的开发者工具控制台
echo.
pause 