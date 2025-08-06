# Windows环境下ArkTS插件安装指南

## 问题分析
在Windows环境下，如果已经安装了VSCode扩展市场的插件版本，直接安装本地版本可能会遇到冲突。

## 解决步骤

### 1. 卸载市场版本插件
```cmd
# 在命令提示符或PowerShell中运行
code --uninstall-extension nailyzero.vscode-naily-ets
```

### 2. 重启VSCode
完全关闭VSCode，然后重新打开。

### 3. 安装本地版本插件
```cmd
# 确保在插件文件所在目录
code --install-extension vscode-naily-ets-0.1.23.vsix
```

### 4. 验证安装
```cmd
# 检查已安装的插件
code --list-extensions | findstr naily
```

### 5. 激活插件
1. 打开一个ArkTS项目
2. 打开一个`.ets`文件
3. 检查扩展是否在"正在运行的扩展"中显示

## 常见问题解决

### 问题1: 插件安装后不显示
**解决方案:**
1. 检查VSCode版本是否支持该插件
2. 查看VSCode的开发者工具控制台是否有错误信息
3. 尝试以管理员身份运行VSCode

### 问题2: 端口3000无法访问
**解决方案:**
1. 检查Windows防火墙设置
2. 确保没有其他程序占用3000端口
3. 运行以下命令检查端口:
```cmd
netstat -ano | findstr :3000
```

### 问题3: 插件功能不工作
**解决方案:**
1. 确保打开了ArkTS项目
2. 确保打开了`.ets`文件
3. 检查VSCode设置中的插件配置
4. 查看VSCode的输出面板中的插件日志

## 测试步骤

### 1. 测试HTTP API
```cmd
# 使用curl测试API（如果安装了curl）
curl -X POST http://localhost:3000/find-definition -H "Content-Type: application/json" -d "{\"filePath\":\"test.ets\",\"line\":0,\"character\":0}"
```

### 2. 使用Python客户端测试
```cmd
python simple_arkts_client.py
```

## 调试信息

### 查看插件日志
1. 在VSCode中按 `Ctrl+Shift+P`
2. 输入 "Developer: Show Logs"
3. 选择 "Extension Host"
4. 查看是否有错误信息

### 查看HTTP服务器状态
```cmd
# 检查端口是否被占用
netstat -ano | findstr :3000

# 如果端口被占用，找到进程ID并结束进程
taskkill /PID <进程ID> /F
```

## 备用方案

如果本地安装仍有问题，可以：

1. **使用市场版本进行基本功能测试**
2. **手动启动HTTP服务器**
3. **使用其他LSP客户端工具**

## 联系支持

如果问题仍然存在，请提供：
1. VSCode版本信息
2. Windows系统版本
3. 错误日志信息
4. 插件安装过程的详细步骤 