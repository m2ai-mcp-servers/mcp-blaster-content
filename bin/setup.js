#!/usr/bin/env node

import { spawn, spawnSync } from 'child_process';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import fs from 'fs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const projectRoot = join(__dirname, '..');
const venvPath = join(projectRoot, '.venv');

console.log('Setting up Blaster MCP server...');

// Find Python 3.11+
function findPython() {
  const candidates = process.platform === 'win32'
    ? ['python', 'python3', 'py']
    : ['python3', 'python'];

  for (const cmd of candidates) {
    try {
      const proc = spawnSync(cmd, ['--version'], { stdio: 'pipe' });
      if (proc.status === 0) {
        const output = proc.stdout.toString();
        const match = output.match(/Python (\d+)\.(\d+)/);
        if (match && (parseInt(match[1]) > 3 ||
            (parseInt(match[1]) === 3 && parseInt(match[2]) >= 11))) {
          return cmd;
        }
      }
    } catch (e) {
      continue;
    }
  }
  throw new Error('Python 3.11+ required. Install from https://python.org');
}

async function setup() {
  const python = findPython();
  console.log(`Using Python: ${python}`);

  // Create venv if it doesn't exist
  if (!fs.existsSync(venvPath)) {
    console.log('Creating virtual environment...');
    const venvProc = spawn(python, ['-m', 'venv', venvPath], {
      cwd: projectRoot,
      stdio: 'inherit'
    });

    await new Promise((resolve, reject) => {
      venvProc.on('exit', (code) => {
        if (code === 0) resolve();
        else reject(new Error(`venv creation failed: ${code}`));
      });
    });
  }

  // Install dependencies
  const pipCmd = process.platform === 'win32'
    ? join(venvPath, 'Scripts', 'pip.exe')
    : join(venvPath, 'bin', 'pip');

  console.log('Installing Python dependencies...');
  const pipProc = spawn(pipCmd, ['install', '-e', '.'], {
    cwd: projectRoot,
    stdio: 'inherit'
  });

  await new Promise((resolve, reject) => {
    pipProc.on('exit', (code) => {
      if (code === 0) {
        console.log('Blaster MCP setup complete');
        resolve();
      } else {
        reject(new Error(`pip install failed: ${code}`));
      }
    });
  });
}

setup().catch(err => {
  console.error('Setup failed:', err.message);
  process.exit(1);
});
