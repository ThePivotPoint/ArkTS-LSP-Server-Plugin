# ArkTS LSP 扩展部署指南

## 🎯 问题分析

你遇到的问题很可能是以下原因之一：
1. **扩展没有正确激活** - HTTP API服务器没有启动
2. **扩展版本不匹配** - 安装的扩展版本不包含HTTP API功能
3. **项目配置问题** - 缺少必要的配置文件
4. **端口冲突** - 3000端口被其他程序占用

## 📋 完整部署步骤

### 第一步：环境准备

```bash
# 1. 确保安装了Node.js (版本 >= 16)
node --version

# 2. 安装pnpm (必需，因为这是monorepo项目)
npm install -g pnpm

# 3. 检查pnpm版本
pnpm --version
```

### 第二步：获取和构建扩展

```bash
# 1. 克隆项目
git clone <项目地址>
cd arkTS

# 2. 安装依赖
pnpm install

# 3. 构建扩展
cd packages/vscode
pnpm run build

# 4. 打包扩展
pnpm run pack
```

### 第三步：安装扩展

```bash
# 1. 卸载旧版本（如果存在）
code --uninstall-extension NailyZero.vscode-naily-ets

# 2. 安装新构建的扩展
code --install-extension vscode-naily-ets-*.vsix

# 3. 重启VSCode
```

### 第四步：配置项目

确保你的ArkTS项目有正确的配置文件：

#### 1. 项目根目录创建 `tsconfig.json`：

```json
{
  "extends": "@arkts/declarations/dist/tsconfig.base.json",
  "compilerOptions": {
    "target": "ESNext",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "lib": ["ESNext"],
    "experimentalDecorators": true,
    "allowArbitraryExtensions": true,
    "allowImportingTsExtensions": true,
    "emitDeclarationOnly": true,
    "strictPropertyInitialization": false,
    "declaration": true,
    "baseUrl": ".",
    "paths": {
      "*": ["./oh_modules/*"],
      "@ohos/*": ["../packages/declarations/ets/api/@ohos/*"],
      "@kit/*": ["../packages/declarations/ets/kits/@kit/*"],
      "component/*": ["../packages/declarations/ets/component/*"],
      "@arkts/*": ["../packages/declarations/ets/arkts/*"]
    }
  },
  "include": [
    "**/*.ets",
    "**/*.ts"
  ],
  "exclude": [
    "node_modules",
    "oh_modules"
  ]
}
```

#### 2. 确保项目结构正确：

```
your-arkts-project/
├── tsconfig.json
├── entry/
│   └── src/
│       └── main/
│           └── ets/
│               └── pages/
│                   └── Index.ets
└── ...
```

### 第五步：激活扩展

#### 方法1：通过文件类型激活
```bash
# 打开一个.ets文件，扩展应该自动激活
code your-arkts-project/entry/src/main/ets/pages/Index.ets
```

#### 方法2：手动激活
```bash
# 在VSCode中按 Ctrl+Shift+P
# 输入 "Developer: Reload Window"
# 然后打开一个.ets文件
```

#### 方法3：检查扩展状态
```bash
# 在VSCode中按 Ctrl+Shift+P
# 输入 "Developer: Show Running Extensions"
# 查看是否有错误信息
```

### 第六步：验证HTTP API服务器

#### 1. 检查端口状态：
```bash
# 检查3000端口是否被占用
lsof -i :3000

# 或者使用netstat
netstat -an | grep 3000
```

#### 2. 测试API端点：
```bash
# 使用curl测试
curl -X POST http://localhost:3000/find-definition \
  -H "Content-Type: application/json" \
  -d '{
    "filePath": "/path/to/your/file.ets",
    "line": 1,
    "character": 1
  }'
```

#### 3. 使用Python客户端测试：
```bash
# 安装依赖
pip install requests

# 运行测试
python arkts_lsp_client.py
```

### 第七步：故障排除

#### 问题1：扩展没有激活
**解决方案：**
```bash
# 1. 检查扩展是否正确安装
code --list-extensions | grep naily

# 2. 强制重新加载
# 在VSCode中按 Ctrl+Shift+P，输入 "Developer: Reload Window"

# 3. 检查输出面板
# 在VSCode中按 Ctrl+Shift+U，查看扩展输出
```

#### 问题2：3000端口没有启动
**解决方案：**
```bash
# 1. 检查扩展日志
# 在VSCode中按 Ctrl+Shift+P，输入 "Developer: Show Logs"

# 2. 手动触发扩展
# 在VSCode中按 Ctrl+Shift+P，输入 "ETS: Find Definition"

# 3. 检查是否有错误信息
```

#### 问题3：API返回404错误
**解决方案：**
```bash
# 1. 确保扩展版本包含HTTP API功能
# 检查扩展版本是否为最新

# 2. 重新构建和安装扩展
cd packages/vscode
pnpm run build
pnpm run pack
code --uninstall-extension NailyZero.vscode-naily-ets
code --install-extension vscode-naily-ets-*.vsix

# 3. 重启VSCode
```

#### 问题4：项目配置问题
**解决方案：**
```bash
# 1. 确保tsconfig.json存在且配置正确
# 2. 确保项目结构符合ArkTS标准
# 3. 检查文件路径是否正确
```

## 🔧 诊断脚本

创建一个诊断脚本来检查环境：

```python
#!/usr/bin/env python3
import requests
import subprocess
import sys
import os

def check_port(port):
    try:
        result = subprocess.run(['lsof', '-i', f':{port}'], 
                              capture_output=True, text=True)
        return result.returncode == 0
    except:
        return False

def test_api():
    try:
        response = requests.post(
            'http://localhost:3000/find-definition',
            json={'filePath': '', 'line': 0, 'character': 0},
            timeout=5
        )
        return response.status_code == 200
    except:
        return False

def main():
    print("🔍 ArkTS LSP 诊断工具")
    print("=" * 40)
    
    # 检查端口
    print("1. 检查3000端口状态...")
    if check_port(3000):
        print("   ✅ 3000端口正在使用")
    else:
        print("   ❌ 3000端口未使用")
    
    # 测试API
    print("2. 测试API连接...")
    if test_api():
        print("   ✅ API连接正常")
    else:
        print("   ❌ API连接失败")
    
    print("\n📋 建议：")
    if not check_port(3000):
        print("- 扩展可能没有正确激活")
        print("- 请打开一个.ets文件")
        print("- 或手动触发扩展命令")
    
    if not test_api():
        print("- HTTP API服务器可能没有启动")
        print("- 请检查扩展是否正确安装")
        print("- 或重新构建和安装扩展")

if __name__ == '__main__':
    main()
```

## 📞 获取帮助

如果问题仍然存在，请提供以下信息：

1. **VSCode版本**：`Help > About`
2. **扩展版本**：`Extensions` 面板中查看
3. **操作系统**：Windows/macOS/Linux
4. **Node.js版本**：`node --version`
5. **项目结构**：截图或描述
6. **错误日志**：从输出面板获取
7. **诊断脚本输出**：运行上面的诊断脚本

## 🎯 常见问题总结

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| 3000端口未启动 | 扩展未激活 | 打开.ets文件或手动触发扩展 |
| API返回404 | 扩展版本不匹配 | 重新构建和安装扩展 |
| 跳转功能正常但API失败 | HTTP服务器未启动 | 检查扩展激活状态 |
| 所有功能都失败 | 项目配置问题 | 检查tsconfig.json和项目结构 |

按照这个指南逐步操作，应该能够成功部署和使用ArkTS LSP扩展的HTTP API功能。 