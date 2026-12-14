// Electron 主进程窗口与系统功能模块。
const { app, BrowserWindow, ipcMain, screen, powerMonitor, clipboard, net } = require('electron');
const { execFile } = require('child_process');
const path = require('path');
const fs = require('fs');
const os = require('os');

// 独立应用标识。
const APP_ID = 'fox-hollow.v1';
if (process.platform === 'win32') app.setAppUserModelId(APP_ID);

// 窗口画布与外框尺寸。
const W = 288 + 8;
const H = 216 + 8;

let win = null;

// 窗口位置与置顶偏好。
const prefsFile = () => path.join(app.getPath('userData'), 'window.json');
function loadPrefs() {
  try { return JSON.parse(fs.readFileSync(prefsFile(), 'utf8')); } catch { return {}; }
}
function savePrefs(patch) {
  try { fs.writeFileSync(prefsFile(), JSON.stringify({ ...loadPrefs(), ...patch })); } catch {}
}

// 屏幕范围与默认右下角位置。
function corner() {
  const { workArea: a } = screen.getPrimaryDisplay();
  return { x: a.x + a.width - W - 24, y: a.y + a.height - H - 24 };
}
const onScreen = (x, y) => screen.getAllDisplays().some(({ workArea: b }) =>
  x + 40 > b.x && x < b.x + b.width - 40 && y >= b.y && y < b.y + b.height - 20);
const startPos = (prefs) => (prefs.x != null && onScreen(prefs.x, prefs.y) ? { x: prefs.x, y: prefs.y } : corner());

function keepOnScreen() {
  const [x, y] = win.getPosition();
  if (onScreen(x, y)) return;
  const c = corner();
  win.setBounds({ ...c, width: W, height: H });
  savePrefs(c);
}

// 置顶控制。
let pinned = true;
function setPinned(on) {
  pinned = on;
  win.setAlwaysOnTop(on, 'screen-saver');
}

// 显示并刷新窗口层级。
function reveal(focus) {
  if (!win || win.isDestroyed()) return;
  keepOnScreen();
  if (win.isMinimized()) win.restore();
  if (focus) win.show(); else win.showInactive();
  if (pinned) {
    win.setAlwaysOnTop(false);
    setPinned(true);
  }
  win.moveTop();
}

function createWindow() {
  const prefs = loadPrefs();
  const iconFile = path.join(__dirname, 'assets', process.platform === 'win32' ? 'icon.ico' : 'icon.png');
  win = new BrowserWindow({
    ...startPos(prefs),
    width: W,
    height: H,
    useContentSize: true,
    frame: false,
    resizable: false,
    maximizable: false,
    fullscreenable: false,
    backgroundColor: '#2a1a10',
    title: 'Fox Hollow',
    icon: iconFile,
    show: false,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
    },
  });
  if (process.platform === 'win32') {
    win.setAppDetails({
      appId: APP_ID,
      appIconPath: iconFile,
      appIconIndex: 0,
      relaunchCommand: `"${process.execPath}" "${__dirname}"`,
      relaunchDisplayName: 'Fox Hollow',
    });
  }
  setPinned(prefs.pinned ?? true);
  win.setMenu(null);
  win.loadFile('index.html');
  setTimeout(() => reveal(false), 4000);
}
ipcMain.on('app:ready', () => reveal(true));

// 休眠恢复与显示器变动监听。
function watchScreen() {
  const later = () => setTimeout(() => reveal(false), 1000);
  powerMonitor.on('resume', later);
  powerMonitor.on('unlock-screen', later);
  screen.on('display-added', later);
  screen.on('display-removed', later);
  screen.on('display-metrics-changed', later);
}

// 窗口边缘拖动。
let grab = null;
ipcMain.on('win:grab', (_e, sx, sy) => {
  if (!win || win.isDestroyed()) return;
  const [x, y] = win.getPosition();
  grab = { sx, sy, x, y };
});
ipcMain.on('win:drag', (_e, sx, sy) => {
  if (!grab || !win || win.isDestroyed()) return;
  win.setBounds({
    x: Math.round(grab.x + sx - grab.sx),
    y: Math.round(grab.y + sy - grab.sy),
    width: W,
    height: H,
  });
});
ipcMain.on('win:release', () => {
  if (!grab) return;
  grab = null;
  if (!win || win.isDestroyed()) return;
  const [x, y] = win.getPosition();
  savePrefs({ x, y });
});

// 右键菜单功能。
ipcMain.handle('win:isPinned', () => pinned);
ipcMain.handle('win:togglePin', () => {
  setPinned(!pinned);
  savePrefs({ pinned });
  return pinned;
});
ipcMain.on('app:quit', () => app.quit());
ipcMain.handle('app:copy', (_e, text) => { clipboard.writeText(String(text)); return true; });

// 开机自启同步。
const login = () => ({ path: process.execPath, args: [__dirname] });
function setAutoStart(on) {
  app.setLoginItemSettings({ ...login(), openAtLogin: on });
  savePrefs({ autoStart: on });
}
function syncAutoStart() {
  if (loadPrefs().autoStart ?? true) setAutoStart(true);
}
ipcMain.handle('app:isAutoStart', () => app.getLoginItemSettings(login()).openAtLogin);
ipcMain.handle('app:toggleAutoStart', () => {
  const on = !app.getLoginItemSettings(login()).openAtLogin;
  setAutoStart(on);
  return on;
});

// 在线下载并覆盖更新代码包。
const ZIP_URL = 'https://codeload.github.com/YUYU-0000/fox-hollow/zip/refs/heads/main';
const quote = (s) => `'${s.replace(/'/g, "''")}'`;
function powershell(cmd) {
  return new Promise((ok, bad) => execFile('powershell.exe',
    ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command',
      `[Console]::OutputEncoding=[Text.Encoding]::UTF8; $ErrorActionPreference='Stop'; ${cmd}`],
    { windowsHide: true }, (err, _out, stderr) => (err ? bad(new Error((stderr || err.message).trim())) : ok())));
}
async function download(file) {
  try {
    const res = await net.fetch(ZIP_URL);
    if (!res.ok) throw new Error(`状态 ${res.status}`);
    fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
  } catch (e) {
    try {
      await powershell(`[Net.ServicePointManager]::SecurityProtocol='Tls12'; ` +
        `Invoke-WebRequest -UseBasicParsing -Uri ${quote(ZIP_URL)} -OutFile ${quote(file)}`);
    } catch (e2) {
      throw new Error(`下载不下来：${e.message}；${e2.message}`);
    }
  }
}
ipcMain.handle('app:update', async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'hollow-'));
  const zip = path.join(tmp, 'new.zip');
  const out = path.join(tmp, 'x');
  try {
    await download(zip);
    try {
      await powershell(`Expand-Archive -Force -LiteralPath ${quote(zip)} -DestinationPath ${quote(out)}`);
    } catch (e) { throw new Error(`解压失败：${e.message}`); }
    try {
      await powershell(`Copy-Item -Recurse -Force -Path (Join-Path ${quote(path.join(out, 'fox-hollow-main'))} '*') ` +
        `-Destination ${quote(__dirname)}`);
    } catch (e) { throw new Error(`换文件失败：${e.message}`); }
    const args = process.argv.slice(1).filter((a) => a !== UPDATED);
    setTimeout(() => { app.relaunch({ args: [...args, UPDATED] }); app.quit(); }, 600);
    return { ok: true };
  } catch (e) {
    return { ok: false, msg: String(e.message || e) };
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

// 单实例启动与更新重连。
const UPDATED = '--updated';
function start() {
  app.on('second-instance', () => { if (win) { reveal(true); win.focus(); } });
  app.on('window-all-closed', () => app.quit());
  app.whenReady().then(() => { syncAutoStart(); createWindow(); watchScreen(); });
}
function claim(triesLeft) {
  if (app.requestSingleInstanceLock()) return start();
  if (triesLeft <= 0) return app.quit();
  setTimeout(() => claim(triesLeft - 1), 500);
}
claim(process.argv.includes(UPDATED) ? 20 : 0);
