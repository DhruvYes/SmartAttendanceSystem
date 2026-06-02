const { contextBridge, ipcRenderer } = require('electron');

// Expose protected methods that allow the renderer process (student.html) to use
// the ipcRenderer without exposing the entire object
contextBridge.exposeInMainWorld('electronAPI', {
    getMacAddress: () => ipcRenderer.invoke('get-mac-address'),
    getConnectedSsid: () => ipcRenderer.invoke('get-connected-ssid')
});
