const { app, BrowserWindow } = require('electron');
const path = require('path');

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
    title: "Admin Dashboard - Smart Attendance",
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true
    }
  });

  // Load the admin-login.html file
  mainWindow.loadFile(path.join(__dirname, 'frontend', 'admin-login.html'));
  
  // Remove default menu for a cleaner look
  mainWindow.setMenuBarVisibility(false);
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
