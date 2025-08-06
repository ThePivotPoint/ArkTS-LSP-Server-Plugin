import * as vscode from 'vscode'
import { createServer, IncomingMessage, ServerResponse } from 'http'

export interface DefinitionRequest {
  filePath: string
  line: number
  character: number
}

export interface DefinitionResponse {
  success: boolean
  locations?: vscode.Location[]
  error?: string
}

export interface SignatureHelpRequest {
  filePath: string
  line: number
  character: number
}

export interface SignatureHelpResponse {
  success: boolean
  signatureHelp?: vscode.SignatureHelp
  error?: string
}

export interface ReferencesRequest {
  filePath: string
  line: number
  character: number
}

export interface ReferencesResponse {
  success: boolean
  locations?: vscode.Location[]
  error?: string
}

export class DefinitionApiServer {
  private server: any
  private context: vscode.ExtensionContext

  constructor(context: vscode.ExtensionContext, private port: number = 3000) {
    this.context = context
  }

  public start() {
    this.server = createServer(async (req: IncomingMessage, res: ServerResponse) => {
      // 设置CORS头
      res.setHeader('Access-Control-Allow-Origin', '*')
      res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
      res.setHeader('Access-Control-Allow-Headers', 'Content-Type')

      if (req.method === 'OPTIONS') {
        res.writeHead(200)
        res.end()
        return
      }

      if (req.method === 'POST') {
        try {
          let body = ''
          req.on('data', (chunk: Buffer) => {
            body += chunk.toString()
          })

          req.on('end', async () => {
            try {
              const data = JSON.parse(body)
              
              if (req.url === '/find-definition') {
                const response = await this.handleFindDefinition(data)
                res.writeHead(200, { 'Content-Type': 'application/json' })
                res.end(JSON.stringify(response))
              } else if (req.url === '/signature-help') {
                const response = await this.handleSignatureHelp(data)
                res.writeHead(200, { 'Content-Type': 'application/json' })
                res.end(JSON.stringify(response))
              } else if (req.url === '/find-references') {
                const response = await this.handleFindReferences(data)
                res.writeHead(200, { 'Content-Type': 'application/json' })
                res.end(JSON.stringify(response))
              } else {
                res.writeHead(404, { 'Content-Type': 'application/json' })
                res.end(JSON.stringify({ 
                  success: false, 
                  error: 'Endpoint not found' 
                }))
              }
            } catch (error) {
              res.writeHead(400, { 'Content-Type': 'application/json' })
              res.end(JSON.stringify({ 
                success: false, 
                error: 'Invalid request format' 
              }))
            }
          })
        } catch (error) {
          res.writeHead(500, { 'Content-Type': 'application/json' })
          res.end(JSON.stringify({ 
            success: false, 
            error: 'Internal server error' 
          }))
        }
      } else {
        res.writeHead(404, { 'Content-Type': 'application/json' })
        res.end(JSON.stringify({ 
          success: false, 
          error: 'Method not allowed' 
        }))
      }
    })

    this.server.listen(this.port, () => {
      console.log(`Definition API server running on port ${this.port}`)
    })
  }

  private async handleFindDefinition(request: DefinitionRequest): Promise<DefinitionResponse> {
    try {
      const uri = vscode.Uri.file(request.filePath)
      const position = new vscode.Position(request.line, request.character)
      
      const locations = await vscode.commands.executeCommand<vscode.Location[]>(
        'vscode.executeDefinitionProvider',
        uri,
        position
      )
      
      return {
        success: true,
        locations: locations || []
      }
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error'
      }
    }
  }

  private async handleFindReferences(request: ReferencesRequest): Promise<ReferencesResponse> {
    try {
      const uri = vscode.Uri.file(request.filePath)
      const position = new vscode.Position(request.line, request.character)
      
      const locations = await vscode.commands.executeCommand<vscode.Location[]>(
        'vscode.executeReferenceProvider',
        uri,
        position
      )
      
      return {
        success: true,
        locations: locations || []
      }
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error'
      }
    }
  }

  private async handleSignatureHelp(request: SignatureHelpRequest): Promise<SignatureHelpResponse> {
    try {
      const uri = vscode.Uri.file(request.filePath)
      const position = new vscode.Position(request.line, request.character)
      
      const signatureHelp = await vscode.commands.executeCommand<vscode.SignatureHelp>(
        'vscode.executeSignatureHelpProvider',
        uri,
        position
      )
      
      return {
        success: true,
        signatureHelp: signatureHelp || undefined
      }
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error'
      }
    }
  }

  public stop() {
    if (this.server) {
      this.server.close()
    }
  }
} 