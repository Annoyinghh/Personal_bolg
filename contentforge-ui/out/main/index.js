"use strict";
const electron = require("electron");
const path = require("path");
const child_process = require("child_process");
let mainWindow = null;
let bridgeProcess = null;
const BRIDGE_PORT = 21570;
function startBridge() {
  return new Promise((resolve, reject) => {
    const dbPath = path.join(electron.app.getPath("userData"), "contentforge.db");
    const pythonPath = path.join(__dirname, "..", "..", "..", "ContentForge");
    bridgeProcess = child_process.spawn("python", ["-m", "contentforge.api"], {
      env: {
        ...process.env,
        PYTHONPATH: pythonPath,
        CONTENTFORGE_DB: dbPath,
        CONTENTFORGE_PORT: String(BRIDGE_PORT)
      },
      stdio: "pipe"
    });
    bridgeProcess.stderr?.on("data", (data) => {
      console.log("[bridge]", data.toString().trim());
    });
    let attempts = 0;
    const maxAttempts = 30;
    const poll = () => {
      fetch(`http://127.0.0.1:${BRIDGE_PORT}/api/health`).then((res) => {
        if (res.ok) {
          resolve();
        } else {
          throw new Error("not ready");
        }
      }).catch(() => {
        attempts++;
        if (attempts >= maxAttempts) {
          reject(new Error("Bridge failed to start"));
        } else {
          setTimeout(poll, 500);
        }
      });
    };
    setTimeout(poll, 1e3);
  });
}
function createWindow() {
  mainWindow = new electron.BrowserWindow({
    width: 1280,
    height: 800,
    minWidth: 960,
    minHeight: 600,
    title: "ContentForge",
    webPreferences: {
      preload: path.join(__dirname, "../preload/index.js"),
      contextIsolation: true,
      nodeIntegration: false
    }
  });
  if (process.env.ELECTRON_RENDERER_URL) {
    mainWindow.loadURL(process.env.ELECTRON_RENDERER_URL);
  } else {
    mainWindow.loadFile(path.join(__dirname, "../renderer/index.html"));
  }
  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}
electron.app.whenReady().then(async () => {
  try {
    await startBridge();
    console.log("Bridge is ready");
  } catch (err) {
    console.error("Failed to start Python bridge:", err);
  }
  createWindow();
  electron.app.on("activate", () => {
    if (electron.BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});
electron.app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    electron.app.quit();
  }
});
electron.app.on("before-quit", () => {
  if (bridgeProcess) {
    bridgeProcess.kill();
    bridgeProcess = null;
  }
});
