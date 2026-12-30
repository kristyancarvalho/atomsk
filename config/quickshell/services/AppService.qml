import QtQuick
import Quickshell
import Quickshell.Io

Item {
    id: service
    visible: false
    required property var controller
    readonly property string rootDir: controller.rootDir
    property var scannedWallpapers: []
    function refreshApps() { if (!apps.running) apps.running = true }
    function refreshWallpapers() {
        wallpapers.running = false
        currentWallpaper.running = true
    }
    Process {
        id: apps
        command: ["python3", service.rootDir + "/scripts/system/desktop-index.py", "watch"]
        running: true
        stdout: SplitParser { splitMarker: "\n"; onRead: data => { try { service.controller.setApplicationEntries(JSON.parse(data)) } catch (error) { console.warn("invalid application index", error) } } }
        onExited: appsRestart.restart()
    }
    Timer { id: appsRestart; interval: 1000; onTriggered: service.refreshApps() }
    Process {
        id: clients
        command: ["python3", service.rootDir + "/scripts/system/desktop-index.py", "clients-watch"]
        running: true
        stdout: SplitParser { splitMarker: "\n"; onRead: data => { try { service.controller.setClientEntries(JSON.parse(data)) } catch (error) { console.warn("invalid window index", error) } } }
        onExited: clientsRestart.restart()
    }
    Timer { id: clientsRestart; interval: 1000; onTriggered: { if (!clients.running) clients.running = true } }
    Process {
        id: wallpapers; command: [service.rootDir + "/scripts/wallpaper", "list"]
        stdout: SplitParser { splitMarker: "\n"; onRead: data => { if (data.length) service.scannedWallpapers.push(data) } }
        onStarted: service.scannedWallpapers = []
        onExited: exitCode => {
            if (exitCode !== 0) return
            if (JSON.stringify(service.scannedWallpapers) !== JSON.stringify(service.controller.wallpaperEntries)) service.controller.wallpaperEntries = service.scannedWallpapers
            thumbnails.running = false
            thumbnails.command = ["python3", service.rootDir + "/scripts/system/thumbnails.py"].concat(service.scannedWallpapers)
            thumbnails.running = true
        }
    }
    Process {
        id: thumbnails
        stdout: SplitParser {
            splitMarker: "\n"
            onRead: data => {
                try {
                    const entry = JSON.parse(data)
                    if (service.controller.wallpaperThumbnails[entry.path] === entry.thumbnail) return
                    service.controller.wallpaperThumbnails = Object.assign({}, service.controller.wallpaperThumbnails, { [entry.path]: entry.thumbnail })
                } catch (error) {
                    console.warn("invalid wallpaper thumbnail", error)
                }
            }
        }
    }
    Process {
        id: currentWallpaper; command: [service.rootDir + "/scripts/wallpaper", "current"]
        stdout: SplitParser { splitMarker: "\n"; onRead: data => service.controller.wallpaperCurrent = data }
        onStarted: service.controller.wallpaperCurrent = ""
        onExited: wallpapers.running = true
    }
}
