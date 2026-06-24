"use strict";
const electron = require("electron");
electron.contextBridge.exposeInMainWorld("contentForge", {
  bridgeUrl: "http://127.0.0.1:21570",
  platform: process.platform
});
