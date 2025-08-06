# ArkTS工程SDK读取机制分析

## 概述
这个工程通过多个层次来读取和处理ArkTS SDK的声明文件，为LSP服务器提供类型信息和定义查找功能。

## 1. SDK声明文件结构

### 声明文件位置
```
packages/declarations/ets/
├── api/          # 系统API声明文件
├── kits/         # 系统Kit声明文件  
├── component/    # 组件声明文件
└── arkts/        # ArkTS语言声明文件
```

### 主要声明文件类型
- **API文件**: `@ohos.*.d.ts` - 系统API声明
- **Kit文件**: `@kit.*.d.ts` - 系统Kit声明
- **组件文件**: `component/*.d.ts` - UI组件声明
- **语言文件**: `arkts/*.d.ts` - ArkTS语言特性声明

## 2. SDK读取流程

### 2.1 声明文件合并 (packages/declarations/src/merge-api.ts)

```typescript
// 合并所有API声明文件
function mergeAllApi() {
  const apis = fg.sync(['ets/api/**/*.d.ts', 'ets/api/**/*.d.ets'])
  for (const api of apis) {
    const content = fs.readFileSync(api, 'utf-8')
    const distContentPath = path.resolve('dist/api', api.replace('ets/api/', ''))
    fs.writeFileSync(distContentPath, `// @ts-nocheck\n${content}`)
  }
}

// 合并所有Kit声明文件
function mergeAllKits() {
  const kits = fg.sync(['ets/kits/**/*.d.ts', 'ets/kits/**/*.d.ets'])
  for (const kit of kits) {
    const content = fs.readFileSync(kit, 'utf-8')
    const distContentPath = path.resolve('dist/kits', kit.replace('ets/kits/', ''))
    fs.writeFileSync(distContentPath, `// @ts-nocheck\n${content}`)
  }
}
```

### 2.2 模块声明生成

```typescript
function generateModuleDeclaration() {
  // 为每个API文件生成模块声明
  const apis = fs.readdirSync('ets/api')
    .filter(api => api.endsWith('.d.ts') || api.endsWith('.d.ets'))
  
  const paths: Record<string, string[]> = {}
  for (const api of apis) {
    const content = fs.readFileSync(path.resolve('ets/api', api), 'utf-8')
    if (!content.includes('export')) return
    paths[api.replace(/\.d\.ts|\.d\.ets$/, '')] = [`./api/${api}`]
  }
}
```

## 3. 语言服务器集成

### 3.1 TypeScript配置解析 (packages/language-server/src/ts-config.ts)

```typescript
export function getCompilerOptions(tsdk: ReturnType<typeof loadTsdkByPath>, params: InitializeParams): import('typescript').CompilerOptions {
  // 解析tsconfig.json
  const projectTsConfigPath = path.resolve(params.rootPath, 'tsconfig.json')
  const tsConfigRaw = fs.readFileSync(projectTsConfigPath, 'utf-8')
  const parsedTsConfig = tsdk.typescript.parseConfigFileTextToJson(projectTsConfigPath, tsConfigRaw).config || {}
  
  // 解析extends配置
  if (typeof parsedTsConfig.extends === 'string') {
    extendsCompilerOptions = resolveExtendsCompilerOptions({
      rootPath: params.rootPath,
      extendsTsConfigPath: parsedTsConfig.extends,
      projectTsConfigPath,
      tsdk,
    })
  }
  
  // 合并配置
  return defu(projectCompilerOptions, extendsCompilerOptions)
}
```

### 3.2 路径映射配置 (sample/tsconfig.json)

```json
{
  "compilerOptions": {
    "paths": {
      "@ohos/*": ["../packages/declarations/ets/api/@ohos/*"],
      "@kit/*": ["../packages/declarations/ets/kits/@kit/*"],
      "component/*": ["../packages/declarations/ets/component/*"],
      "@arkts/*": ["../packages/declarations/ets/arkts/*"]
    }
  }
}
```

## 4. 语言插件处理

### 4.1 语言插件注册 (packages/language-server/src/language-plugin.ts)

```typescript
export function getLanguagePlugins(ts: typeof import('typescript'), compilerOptions: import('typescript').CompilerOptions): LanguagePlugin<string | URI>[] {
  return [
    {
      typescript: {
        extraFileExtensions: [
          { extension: 'ets', isMixedContent: false, scriptKind: ts.ScriptKind.TS },
          { extension: 'd.ets', isMixedContent: false, scriptKind: ts.ScriptKind.TS },
        ],
        resolveHiddenExtensions: true,
        getServiceScript(root) {
          return {
            code: root,
            extension: '.ets',
            scriptKind: 3 satisfies typeof ts.ScriptKind.TS,
          }
        },
      },
      createVirtualCode(uri, languageId, snapshot) {
        return new EtsVirtualCode({
          filePath: typeof uri === 'string' ? uri : uri.path,
          ast: ts.createSourceFile(
            `index.ts`,
            snapshot.getText(0, snapshot.getLength()).toString(),
            99 satisfies typeof ts.ScriptTarget.Latest,
          ),
          languageId,
          plugins: resolvePlugins([etsPlugin({ ts, compilerOptions })]),
        })
      },
    },
  ]
}
```

### 4.2 ArkTS语法转换 (packages/language-server/src/new.ts)

```typescript
export function etsPlugin({ ts }: { ts: typeof import('typescript'), compilerOptions: import('typescript').CompilerOptions }): import('ts-macro').TsmLanguagePlugin {
  return {
    name: 'ets-plugin',
    enforce: 'pre' as const,
    resolveVirtualCode({ ast, codes, filePath }) {
      // 处理结构体转换
      const structs = extractStructs(text)
      for (const struct of structs) {
        // 将struct转换为class
        replaceRange(codes, struct.structKeywordStart, struct.structKeywordEnd, `class`)
        // 添加类型声明
        replaceRange(codes, struct.end, struct.end, `\ndeclare var ${originalStructName}: typeof ${transformStructName}`)
      }
      
      // 处理装饰器
      replaceDecoratorAtSymbol(codes, firstLevelFunctionDeclarationPositions)
      
      // 处理调用表达式
      transformCallExpressionWithBlock(text, codes, ts, ast)
    },
  }
}
```

## 5. VSCode扩展集成

### 5.1 语言服务器启动 (packages/vscode/src/ets-language-server.ts)

```typescript
export class ETSLanguageServer extends LanguageServer {
  public async start(): Promise<LabsInfo> {
    const serverModule = vscode.Uri.joinPath(this.context.extensionUri, 'dist', 'server.js')
    const serverOptions = this.getServerOptions(serverModule, runOptions, debugOptions)
    const clientOptions = await this.getClientOptions()
    
    this._client = new LanguageClient(
      'ets-language-server',
      'ETS Language Server',
      serverOptions,
      clientOptions,
    )
    
    await this._client.start()
    
    // 添加tsconfig.json文件监听
    const tsConfigPaths = super.getTsConfigPaths()
    this.watcher.add(tsConfigPaths)
  }
}
```

### 5.2 配置监听 (packages/vscode/src/language-server.ts)

```typescript
protected getTsConfigPaths(configPath: string = 'tsconfig.json'): string[] {
  const workspaceRoot = this.getWorkspaceRoot()
  const fullConfigPath = path.resolve(workspaceRoot, configPath)
  
  // 解析tsconfig.json文件
  const configFile = fs.readFileSync(fullConfigPath, 'utf-8')
  const parsedConfig = parseJsonConfigFileContent(parseConfigFileTextToJson(fullConfigPath, configFile).config || {}, sys, workspaceRoot)
  
  // 递归解析extends和references
  if (parsedConfig.raw && parsedConfig.raw.extends) {
    // 处理extends配置
  }
  
  if (parsedConfig.projectReferences) {
    // 处理references配置
  }
  
  return referencedConfigPaths
}
```

## 6. SDK读取的关键点

### 6.1 声明文件来源
- **官方SDK**: 从HarmonyOS官方SDK中提取的声明文件
- **自定义声明**: 项目自定义的ArkTS语言特性声明
- **组件声明**: UI组件的类型声明

### 6.2 路径映射机制
```json
{
  "@ohos/*": ["../packages/declarations/ets/api/@ohos/*"],
  "@kit/*": ["../packages/declarations/ets/kits/@kit/*"],
  "component/*": ["../packages/declarations/ets/component/*"]
}
```

### 6.3 类型解析流程
1. **声明文件合并** → 将所有.d.ts文件合并到dist目录
2. **路径映射配置** → 在tsconfig.json中配置模块路径
3. **语言服务器启动** → 加载TypeScript服务和ArkTS插件
4. **语法转换** → 将ArkTS语法转换为TypeScript
5. **类型检查** → 使用TypeScript引擎进行类型检查

## 7. 实际应用示例

### 7.1 系统API查找
```typescript
import router from '@ohos.router'
// 当查找router的定义时，会查找packages/declarations/ets/api/@ohos.router.d.ts
```

### 7.2 组件定义查找
```typescript
Text("Hello")
// 当查找Text的定义时，会查找packages/declarations/ets/component/Text.d.ts
```

### 7.3 装饰器定义查找
```typescript
@Entry
@Component
// 当查找装饰器定义时，会查找packages/declarations/ets/arkts/中的声明文件
```

## 总结

这个工程通过以下方式读取SDK：

1. **声明文件管理**: 在`packages/declarations/ets/`目录下组织所有SDK声明文件
2. **构建时合并**: 使用`merge-api.ts`在构建时将声明文件合并到dist目录
3. **运行时映射**: 通过tsconfig.json的paths配置将模块路径映射到声明文件
4. **语言服务器集成**: 在LSP服务器中加载这些声明文件进行类型检查
5. **语法转换**: 使用ArkTS插件将ArkTS语法转换为TypeScript进行解析

这样，LSP服务器就能够读取SDK中的类型信息，为开发者提供准确的代码补全、定义查找、引用查找等功能。 