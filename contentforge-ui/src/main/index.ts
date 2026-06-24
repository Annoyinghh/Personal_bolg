import { app, BrowserWindow } from 'electron'
import { join } from 'path'
import { spawn, ChildProcess } from 'child_process'

let mainWindow: BrowserWindow | null = null
let bridgeProcess: ChildProcess | null = null

const BRIDGE_PORT = 21570

function startBridge(): Promise<void> {
  return new Promise((resolve, reject) => {
    const dbPath = join(app.getPath('userData'), 'contentforge.db')
    // Resolve the ContentForge Python package path (sibling directory)
    const pythonPath = join(__dirname, '..', '..', '..', 'ContentForge')

    bridgeProcess = spawn('python', ['-m', 'contentforge.api'], {
      env: {
        ...process.env,
        PYTHONPATH: pythonPath,
        CONTENTFORGE_DB: dbPath,
        CONTENTFORGE_PORT: String(BRIDGE_PORT),
      },
      stdio: 'pipe',
    })

    bridgeProcess.stderr?.on('data', (data: Buffer) => {
      console.log('[bridge]', data.toString().trim())
    })

    // Poll health endpoint until ready
    let attempts = 0
    const maxAttempts = 30
    const poll = () => {
      fetch(`http://127.0.0.1:${BRIDGE_PORT}/api/health`)
        .then((res) => {
          if (res.ok) {
            resolve()
          } else {
            throw new Error('not ready')
          }
        })
        .catch(() => {
          attempts++
          if (attempts >= maxAttempts) {
            reject(new Error('Bridge failed to start'))
          } else {
            setTimeout(poll, 500)
          }
        })
    }
    setTimeout(poll, 1000)
  })
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 800,
    minWidth: 960,
    minHeight: 600,
    title: 'ContentForge',
    webPreferences: {
      preload: join(__dirname, '../preload/index.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
  })

  if (process.env.ELECTRON_RENDERER_URL) {
    mainWindow.loadURL(process.env.ELECTRON_RENDERER_URL)
  } else {
    mainWindow.loadFile(join(__dirname, '../renderer/index.html'))
  }

  mainWindow.on('closed', () => {
    mainWindow = null
  })
}

app.whenReady().then(async () => {
  try {
    await startBridge()
    console.log('Bridge is ready')
  } catch (err) {
    console.error('Failed to start Python bridge:', err)
  }

  createWindow()

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow()
    }
  })
})

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit()
  }
})

app.on('before-quit', () => {
  if (bridgeProcess) {
    bridgeProcess.kill()
    bridgeProcess = null
  }
})
