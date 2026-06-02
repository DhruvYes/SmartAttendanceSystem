const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const getMAC = require('getmac').default;

// Append command line switches to disable GPU and sandbox completely
app.commandLine.appendSwitch('no-sandbox');
app.commandLine.appendSwitch('disable-gpu');
app.commandLine.appendSwitch('disable-software-rasterizer');
app.commandLine.appendSwitch('disable-gpu-sandbox');

// Disable hardware acceleration
app.disableHardwareAcceleration();

// Handle uncaught exceptions gracefully to prevent crash-on-start
process.on('uncaughtException', (error) => {
  console.error("Uncaught Exception in Main Process:", error);
});

function createWindow () {
  const mainWindow = new BrowserWindow({
    width: 1280,
    height: 800,
    title: "Smart Attendance System",
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true
    }
  });

  // Load the login.html file directly from the bundled frontend
  mainWindow.loadFile(path.join(__dirname, 'frontend', 'login.html'));
  
  // Optional: open dev tools to help debug
  // mainWindow.webContents.openDevTools();
}

app.whenReady().then(() => {
  createWindow();

  app.on('activate', function () {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', function () {
  if (process.platform !== 'darwin') app.quit();
});

const { exec } = require('child_process');

// Handle the MAC address request securely
ipcMain.handle('get-mac-address', async () => {
  try {
    const mac = getMAC();
    console.log("Extracted MAC Address:", mac);
    return mac.toLowerCase().trim();
  } catch (error) {
    console.error("Failed to get MAC address:", error);
    return null;
  }
});

// Handle SSID detection
ipcMain.handle('get-connected-ssid', async () => {
  return new Promise((resolve) => {
    exec('netsh wlan show interfaces', (error, stdout, stderr) => {
      if (error) {
        console.error("Failed to get SSID:", error);
        resolve("Disconnected/Wired");
        return;
      }
      const lines = stdout.split('\n');
      for (let line of lines) {
        if (line.trim().startsWith("SSID")) {
          const parts = line.split(':');
          if (parts.length > 1) {
            resolve(parts[1].trim());
            return;
          }
        }
      }
      resolve("Disconnected/Wired");
    });
  });
});
