#!/usr/bin/env node

import { spawn, spawnSync } from 'child_process';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import fs from 'fs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const projectRoot = join(__dirname, '..');

// Python executable discovery
function findPython() {
  const candidates = process.platform === 'win32'
    ? ['python', 'python3', 'py']
    : ['python3', 'python'];

  for (const cmd of candidates) {
    try {
      const result = spawnSync(cmd, ['--version'], { stdio: 'pipe' });
      if (result.status === 0) return cmd;
    } catch (e) {
      continue;
    }
  }
  throw new Error('Python 3.11+ not found. Install from https://python.org');
}

// Check if venv exists
const venvPath = join(projectRoot, '.venv');
const venvPython = process.platform === 'win32'
  ? join(venvPath, 'Scripts', 'python.exe')
  : join(venvPath, 'bin', 'python');

let pythonCmd;

if (fs.existsSync(venvPython)) {
  pythonCmd = venvPython;
} else {
  pythonCmd = findPython();
  console.error('Warning: Virtual environment not found. Using system Python.');
  console.error('Run: npm run postinstall');
}

// Spawn Python MCP server
const server = spawn(
  pythonCmd,
  ['-m', 'blaster.server'],
  {
    cwd: projectRoot,
    stdio: ['inherit', 'inherit', 'inherit'],
    env: {
      ...process.env,
      PYTHONPATH: join(projectRoot, 'src')
    }
  }
);

server.on('exit', (code) => {
  process.exit(code || 0);
});

process.on('SIGINT', () => {
  server.kill('SIGINT');
});

process.on('SIGTERM', () => {
  server.kill('SIGTERM');
});
