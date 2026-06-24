import { app, BrowserWindow, ipcMain } from 'electron';
import path from 'path';
import { fileURLToPath } from 'url';
import { spawn } from 'child_process';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

let mainWindow;
let pythonProcess;

const isDev = process.env.NODE_ENV === 'development';

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    titleBarStyle: 'hidden', // Custom title bar
    titleBarOverlay: {
      color: '#1e1e1e',
      symbolColor: '#ffffff'
    },
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: true,
      contextIsolation: false
    }
  });

  if (isDev) {
    mainWindow.loadURL('http://localhost:5173');
    mainWindow.webContents.openDevTools();
  } else {
    mainWindow.loadFile(path.join(__dirname, '../dist/index.html'));
  }
}

function startPythonEngine() {
  const isWindows = process.platform === 'win32';
  const pythonExecutable = path.join(__dirname, '../../engine/venv/Scripts/python.exe');
  const enginePath = path.join(__dirname, '../../engine/main.py');
  
  try {
    pythonProcess = spawn(pythonExecutable, [enginePath]);
    
    pythonProcess.stdout.on('data', (data) => {
      console.log(`[Python Engine]: ${data}`);
    });
    pythonProcess.stderr.on('data', (data) => {
      console.error(`[Python Engine Error]: ${data}`);
    });
  } catch (err) {
    console.error('Failed to start python engine:', err);
  }
}

app.whenReady().then(() => {
  startPythonEngine();
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});

app.on('quit', () => {
  if (pythonProcess) {
    pythonProcess.kill();
  }
});
