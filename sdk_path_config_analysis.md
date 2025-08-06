# ArkTS工程SDK路径配置读取机制分析

## 概述
这个工程在VSCode扩展中提供了多个SDK路径配置选项，用于配置不同的开发工具路径。这些配置通过VSCode的设置系统进行管理，并在扩展运行时被读取和使用。

## 1. VSCode配置定义

### 配置项定义位置
**文件**: `packages/vscode/package.json`

```json
{
  "configuration": {
    "title": "Naily's ArkTS Support",
    "properties": {
      "ets.verification.enabled": {
        "type": "boolean",
        "description": "是否启用TypeScript验证。更改此选项需要重启您的IDE,默认启用。如果关闭,将丧失TypeScript的类型校验以及红线提示。",
        "default": true
      },
      "ets.codelinterBinPath": {
        "type": "string",
        "description": "Code Linter的二进制文件路径。",
        "default": ""
      },
      "ets.ohpmPath": {
        "type": "string",
        "description": "ohpm的路径。",
        "default": ""
      },
      "ets.ohpmAutoInstall": {
        "type": "boolean",
        "description": "打开一个新项目时，是否自动安装依赖。",
        "default": true
      },
      "ets.hvigorwPath": {
        "type": "string",
        "description": "hvigorw编译器的路径。",
        "default": ""
      },
      "ets.hvigorwAutoSync": {
        "type": "boolean",
        "description": "打开一个新项目时，是否自动同步hvigorw编译器信息。",
        "default": true
      }
    }
  }
}
```

## 2. 配置读取实现

### 2.1 Code Linter路径配置读取

**文件**: `packages/vscode/src/code-linter.ts`

```typescript
export class CodeLinterExecutor extends FileSystem {
  public async run(): Promise<void> {
    // 从VSCode配置中读取Code Linter路径
    const codelinterBinPath = vscode.workspace.getConfiguration('ets').get('codelinterBinPath') as string
    
    if (!codelinterBinPath) {
      vscode.window.showInformationMessage('Code Linter is disabled.')
      return
    }
    
    const statusBarMessage = vscode.window.setStatusBarMessage('Running Code Linter...')

    try {
      const result = await this.getJSONOutput(codelinterBinPath)
      this.diagnosticCollection.clear()
      await this.lint(result)
      vscode.window.setStatusBarMessage('Code Linter finished.', 1000)
    }
    catch (error) {
      vscode.window.showErrorMessage(`Failed to run Code Linter. Please check your configuration.`)
      console.error(error)
    }
    finally {
      statusBarMessage.dispose()
    }
  }
}
```

### 2.2 OHPM路径配置读取

**文件**: `packages/vscode/src/ohpm-installer.ts`

```typescript
export class OhpmInstaller extends FileSystem {
  private async install(ohpmPath: string) {
    const workspaceRoot = this.getWorkspaceRoot()
    if (!workspaceRoot) return
    if (!fs.existsSync(path.join(workspaceRoot, 'oh-package.json5'))) return

    const terminal = vscode.window.createTerminal({
      name: 'ohpm install',
    })

    terminal.sendText(`${ohpmPath} install`)
    terminal.show()
    this.log(`✅ ohpm install started.`)
  }

  public static fromContext(_context: vscode.ExtensionContext): OhpmInstaller {
    const ohpmInstaller = new OhpmInstaller()
    
    // 从VSCode配置中读取OHPM路径
    const ohpmPath = vscode.workspace.getConfiguration('ets').get('ohpmPath') as string
    if (!ohpmPath) return ohpmInstaller
    if (!fs.existsSync(ohpmPath)) {
      vscode.window.showErrorMessage('ohpm path is not found, please check the ets.ohpmPath configuration.')
      ohpmInstaller.log(`❌ ohpm path is not found, please check the ets.ohpmPath configuration.`)
      return ohpmInstaller
    }

    // 检查自动安装设置
    const ohpmAutoInstall = vscode.workspace.getConfiguration('ets').get('ohpmAutoInstall') as boolean
    if (!ohpmAutoInstall) return ohpmInstaller
    
    ohpmInstaller.install(ohpmPath)
    return ohpmInstaller
  }
}
```

### 2.3 Hvigorw路径配置读取

**文件**: `packages/vscode/src/hvigorw-installer.ts`

```typescript
export class HvigorwInstaller extends FileSystem {
  private async sync(hvigorwPath: string) {
    const workspaceRoot = this.getWorkspaceRoot()
    if (!workspaceRoot) return
    if (!fs.existsSync(path.join(workspaceRoot, 'hvigorfile.ts'))) return

    const terminal = vscode.window.createTerminal({
      name: 'hvigorw --sync',
    })
    terminal.sendText(`${hvigorwPath} --sync`)
    this.log(`🎆 hvigorw --sync started.`)
  }

  public static fromContext(_context: vscode.ExtensionContext): HvigorwInstaller {
    const hvigorwInstaller = new HvigorwInstaller()
    
    // 从VSCode配置中读取Hvigorw路径
    const hvigorwPath = vscode.workspace.getConfiguration('ets').get('hvigorwPath') as string
    if (!hvigorwPath) return hvigorwInstaller
    if (!fs.existsSync(hvigorwPath)) {
      hvigorwInstaller.log(`❌ hvigorw path is not found, please check the ets.hvigorwPath configuration.`)
      return hvigorwInstaller
    }
    
    // 检查自动同步设置
    const hvigorwAutoSync = vscode.workspace.getConfiguration('ets').get('hvigorwAutoSync') as boolean
    if (!hvigorwAutoSync) return hvigorwInstaller
    
    hvigorwInstaller.sync(hvigorwPath)
    return hvigorwInstaller
  }
}
```

## 3. 配置读取模式

### 3.1 统一的配置读取方式

所有配置都使用相同的模式进行读取：

```typescript
// 读取配置的通用模式
const configValue = vscode.workspace.getConfiguration('ets').get('configKey') as ConfigType
```

### 3.2 配置验证机制

每个配置读取后都会进行验证：

1. **路径存在性检查**: 使用`fs.existsSync()`验证路径是否存在
2. **错误提示**: 当配置无效时显示错误消息
3. **默认值处理**: 当配置为空时使用默认行为

## 4. VSCode设置界面

### 4.1 设置访问方式

用户可以通过以下方式访问这些配置：

1. **VSCode设置界面**: `Ctrl/Cmd + ,` → 搜索 "ets"
2. **设置JSON**: 直接编辑`settings.json`文件
3. **工作区设置**: 项目特定的配置

### 4.2 配置示例

```json
{
  "ets.codelinterBinPath": "/path/to/codelinter/bin",
  "ets.ohpmPath": "/path/to/ohpm",
  "ets.hvigorwPath": "/path/to/hvigorw",
  "ets.ohpmAutoInstall": true,
  "ets.hvigorwAutoSync": true,
  "ets.verification.enabled": true
}
```

## 5. 配置使用场景

### 5.1 Code Linter配置
- **用途**: 配置ArkTS代码检查工具的路径
- **触发时机**: 文件保存时自动运行
- **功能**: 提供代码质量检查和错误提示

### 5.2 OHPM配置
- **用途**: 配置OpenHarmony包管理器的路径
- **触发时机**: 打开项目时自动安装依赖
- **功能**: 管理项目依赖包

### 5.3 Hvigorw配置
- **用途**: 配置HarmonyOS构建工具的路径
- **触发时机**: 打开项目时自动同步构建配置
- **功能**: 项目构建和编译

## 6. 配置读取流程

### 6.1 扩展启动时
```typescript
// packages/vscode/src/extension.ts
export async function activate(context: vscode.ExtensionContext) {
  // 初始化Code Linter
  CodeLinterExecutor.fromContext(context)
  
  // 初始化OHPM安装器
  OhpmInstaller.fromContext(context)
  
  // 初始化Hvigorw安装器
  HvigorwInstaller.fromContext(context)
}
```

### 6.2 配置读取时机
1. **扩展激活时**: 读取所有配置并初始化相应服务
2. **文件保存时**: Code Linter重新运行
3. **项目打开时**: OHPM和Hvigorw自动执行

## 7. 错误处理

### 7.1 路径不存在处理
```typescript
if (!fs.existsSync(configPath)) {
  vscode.window.showErrorMessage('Path is not found, please check the configuration.')
  return
}
```

### 7.2 配置为空处理
```typescript
if (!configValue) {
  // 使用默认行为或跳过功能
  return
}
```

## 总结

这个工程通过VSCode的配置系统来管理SDK路径：

1. **配置定义**: 在`package.json`中定义配置项和默认值
2. **配置读取**: 使用`vscode.workspace.getConfiguration('ets').get()`读取配置
3. **配置验证**: 检查路径存在性和配置有效性
4. **功能集成**: 将配置应用到相应的功能模块中

用户可以在VSCode设置中配置这些路径，扩展会在运行时读取这些配置并执行相应的功能。 