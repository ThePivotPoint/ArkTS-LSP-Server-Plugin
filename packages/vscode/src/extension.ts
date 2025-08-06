import * as vscode from 'vscode'
import { CodeLinterExecutor } from './code-linter'
import { ETSLanguageServer } from './ets-language-server'
import { HvigorwInstaller } from './hvigorw-installer'
import { OhpmInstaller } from './ohpm-installer'
import { DefinitionApiServer } from './definition-api'

let languageServer: ETSLanguageServer
let definitionApiServer: DefinitionApiServer

export async function activate(context: vscode.ExtensionContext) {
  // Initialize the volar language server
  languageServer = new ETSLanguageServer(context)
  // Initialize the Code Linter Executor
  CodeLinterExecutor.fromContext(context)
  // Initialize the Ohpm Installer
  OhpmInstaller.fromContext(context)
  // Initialize the Hvigorw Installer
  HvigorwInstaller.fromContext(context)

  // Initialize and start the Definition API Server
  definitionApiServer = new DefinitionApiServer(context, 3000)
  definitionApiServer.start()

  // Add command for testing definition lookup
  context.subscriptions.push(
    vscode.commands.registerCommand('ets.findDefinition', async () => {
      const editor = vscode.window.activeTextEditor
      if (!editor) {
        vscode.window.showErrorMessage('No active editor')
        return
      }

      const position = editor.selection.active
      const uri = editor.document.uri
      
      try {
        const locations = await vscode.commands.executeCommand<vscode.Location[]>(
          'vscode.executeDefinitionProvider',
          uri,
          position
        )
        
        if (locations && locations.length > 0) {
          const location = locations[0]
          vscode.window.showInformationMessage(
            `找到定义: ${location.uri.fsPath}:${location.range.start.line + 1}:${location.range.start.character + 1}`
          )
          
          // 打开定义文件
          const doc = await vscode.workspace.openTextDocument(location.uri)
          const newEditor = await vscode.window.showTextDocument(doc)
          newEditor.selection = new vscode.Selection(
            location.range.start,
            location.range.end
          )
        } else {
          vscode.window.showInformationMessage('未找到定义')
        }
      } catch (error) {
        vscode.window.showErrorMessage(`查找定义失败: ${error}`)
      }
    })
  )

  // Add command for testing references lookup
  context.subscriptions.push(
    vscode.commands.registerCommand('ets.findReferences', async () => {
      const editor = vscode.window.activeTextEditor
      if (!editor) {
        vscode.window.showErrorMessage('No active editor')
        return
      }

      const position = editor.selection.active
      const uri = editor.document.uri
      
      try {
        const locations = await vscode.commands.executeCommand<vscode.Location[]>(
          'vscode.executeReferenceProvider',
          uri,
          position
        )
        
        if (locations && locations.length > 0) {
          vscode.window.showInformationMessage(
            `找到 ${locations.length} 个引用`
          )
          
          // 显示引用列表
          const items = locations.map((location, index) => ({
            label: `${index + 1}. ${location.uri.fsPath}`,
            description: `第${location.range.start.line + 1}行, 第${location.range.start.character + 1}列`,
            location: location
          }))
          
          const selected = await vscode.window.showQuickPick(items, {
            placeHolder: '选择要跳转的引用'
          })
          
          if (selected) {
            // 打开引用文件
            const doc = await vscode.workspace.openTextDocument(selected.location.uri)
            const newEditor = await vscode.window.showTextDocument(doc)
            newEditor.selection = new vscode.Selection(
              selected.location.range.start,
              selected.location.range.end
            )
          }
        } else {
          vscode.window.showInformationMessage('未找到引用')
        }
      } catch (error) {
        vscode.window.showErrorMessage(`查找引用失败: ${error}`)
      }
    })
  )

  // Return the language server to support the volar lab
  return await languageServer.start()
}

export function deactivate(): Thenable<any> | undefined {
  definitionApiServer?.stop()
  return languageServer?.stop()
}
