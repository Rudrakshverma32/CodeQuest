'use strict';

const { spawn, spawnSync } = require('child_process');
const path = require('path');
const fs = require('fs');

const ROOT = path.resolve(__dirname, '..');

function probePython(cmd, baseArgs) {
  try {
    const check = spawnSync(
      cmd,
      [...baseArgs, '-c', 'import sys, sqlite3; sys.exit(0 if sys.version_info >= (3,10) else 1)'],
      { cwd: ROOT, stdio: 'ignore', windowsHide: true }
    );
    return check.status === 0;
  } catch {
    return false;
  }
}

function findPython() {
  const candidates = [];
  if (process.env.CQ_PYTHON) candidates.push([process.env.CQ_PYTHON, []]);
  if (process.platform === 'win32') {
    candidates.push(['py', ['-3.13']]);
    candidates.push(['py', ['-3']]);
    const localAppData = process.env.LOCALAPPDATA;
    if (localAppData) {
      candidates.push([path.join(localAppData, 'Programs', 'Python', 'Python313', 'python.exe'), []]);
      candidates.push([path.join(localAppData, 'Programs', 'Python', 'Python312', 'python.exe'), []]);
    }
    candidates.push(['python', []]);
    candidates.push(['python3', []]);
  } else {
    candidates.push(['python3', []]);
    candidates.push(['python', []]);
  }
  for (const [cmd, baseArgs] of candidates) {
    if (path.isAbsolute(cmd) && !fs.existsSync(cmd)) continue;
    if (probePython(cmd, baseArgs)) return { cmd, baseArgs };
  }
  return null;
}

const py = findPython();
if (!py) {
  console.error(
    'Python 3.10+ with SQLite is required to run CodeQuest.\n' +
    'Install it from https://www.python.org/downloads/windows/ (enable the py launcher, SQLite, and Tcl/Tk).'
  );
  process.exit(1);
}

const userArgs = process.argv.slice(2);
const env = { ...process.env, PYTHONUTF8: '1', PYTHONIOENCODING: 'utf-8' };

let targetArgs;
if (userArgs.includes('--check')) {
  targetArgs = [...py.baseArgs, '-X', 'utf8', 'windows_start.py', '--check'];
} else if (userArgs.includes('--diagnose')) {
  targetArgs = [...py.baseArgs, '-X', 'utf8', path.join('tools', 'diagnose.py')];
} else if (userArgs.includes('--test')) {
  targetArgs = [...py.baseArgs, '-B', '-X', 'utf8', path.join('tests', 'run_all.py'), '--windows-smoke'];
} else {
  const promptMode = userArgs.includes('--prompt');
  const forwarded = userArgs.filter((a) => a !== '--prompt');
  const hasPort = forwarded.some((a) => a === '--port' || /^\d+$/.test(a));
  targetArgs = [
    ...py.baseArgs,
    '-X', 'utf8',
    'windows_start.py',
    '--localhost',
    ...(promptMode ? ['--trusted'] : ['--direct']),
    ...(hasPort ? [] : ['--port', process.env.PORT || '3000']),
    ...forwarded,
  ];
}

const child = spawn(py.cmd, targetArgs, {
  cwd: ROOT,
  env,
  stdio: 'inherit',
  windowsHide: false,
});

const shutdown = (sig) => {
  if (!child.killed) {
    try { child.kill(sig); } catch {}
  }
};
process.on('SIGINT', () => shutdown('SIGINT'));
process.on('SIGTERM', () => shutdown('SIGTERM'));
child.on('exit', (code, signal) => {
  if (signal) process.exit(1);
  process.exit(code ?? 0);
});
