#!/usr/bin/env node

const fs = require('fs');
const os = require('os');
const path = require('path');

function parseArgs(argv) {
  const args = {};
  for (let index = 2; index < argv.length; index += 1) {
    const current = argv[index];
    if (!current.startsWith('--')) continue;
    const key = current.slice(2);
    const value = argv[index + 1];
    if (value && !value.startsWith('--')) {
      args[key] = value;
      index += 1;
    } else {
      args[key] = 'true';
    }
  }
  return args;
}

function ensureDir(target) {
  fs.mkdirSync(target, { recursive: true });
}

function copyRecursive(source, target) {
  fs.cpSync(source, target, {
    recursive: true,
    force: true,
    filter: (src) => {
      const base = path.basename(src);
      if (
        base === 'Cache' ||
        base === 'Code Cache' ||
        base === 'GPUCache' ||
        base === 'GrShaderCache' ||
        base === 'DawnGraphiteCache' ||
        base === 'DawnWebGPUCache' ||
        base === 'VideoDecodeStats' ||
        base === 'blob_storage'
      ) {
        return false;
      }
      return true;
    },
  });
}

async function main() {
  const args = parseArgs(process.argv);
  const url = args.url;
  const outputHtml = args['output-html'];
  const outputJson = args['output-json'];
  const chromeRoot = args['chrome-root'] || path.join(os.homedir(), 'Library/Application Support/Google/Chrome');
  const profileDir = args['profile-dir'] || 'Default';
  const channel = args.channel || 'chrome';
  const waitMs = Number(args['wait-ms'] || '4000');
  const headed = args.headed === 'true';

  if (!url || !outputHtml) {
    throw new Error('Usage: browser_session_snapshot.js --url <url> --output-html <path> [--output-json <path>] [--profile-dir <Profile 9>]');
  }

  const { chromium } = require('playwright');

  const tempRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'chrome-session-snapshot-'));
  const sourceRoot = chromeRoot;
  const sourceProfile = path.join(sourceRoot, profileDir);
  if (!fs.existsSync(sourceProfile)) {
    throw new Error(`Chrome profile does not exist: ${sourceProfile}`);
  }

  ensureDir(tempRoot);
  const localState = path.join(sourceRoot, 'Local State');
  if (fs.existsSync(localState)) {
    fs.copyFileSync(localState, path.join(tempRoot, 'Local State'));
  }

  copyRecursive(sourceProfile, path.join(tempRoot, profileDir));

  let context;
  try {
    context = await chromium.launchPersistentContext(tempRoot, {
      channel,
      headless: !headed,
      args: [`--profile-directory=${profileDir}`],
    });
    const page = context.pages()[0] || (await context.newPage());
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
    await page.waitForTimeout(waitMs);
    const content = await page.content();
    ensureDir(path.dirname(outputHtml));
    fs.writeFileSync(outputHtml, content, 'utf8');

    if (outputJson) {
      const payload = {
        url: page.url(),
        title: await page.title(),
        fetchedAt: new Date().toISOString(),
      };
      ensureDir(path.dirname(outputJson));
      fs.writeFileSync(outputJson, JSON.stringify(payload, null, 2) + '\n', 'utf8');
    }
  } finally {
    if (context) {
      await context.close();
    }
    fs.rmSync(tempRoot, { recursive: true, force: true });
  }
}

main().catch((error) => {
  console.error(String(error && error.stack ? error.stack : error));
  process.exit(1);
});
