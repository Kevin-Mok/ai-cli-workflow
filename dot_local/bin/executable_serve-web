#!/usr/bin/env node
/**
 * serve-web - start any local web project on a free port with one command.
 *
 * Why: a hardcoded port makes `pnpm start` and `pnpm dev` crash with
 * EADDRINUSE when another service owns 3000. This wrapper probes the port,
 * scans upward, and prints the URL it actually used.
 *
 * Usage:
 *   serve-web                  # static export if out/index.html exists, else the dev script
 *   serve-web dev              # run the project's dev script on a free port
 *   serve-web static           # serve out/, dist/, build/, public/ or the project root
 *   serve-web --init           # install scripts/serve.mjs and wire package.json
 *   serve-web --dry-run        # print the plan without starting a server
 *   serve-web --port 4317      # first port to try
 *   serve-web --strict-port    # fail when --port is busy instead of scanning
 *   serve-web --no-tailscale   # local-only; skip the phone (tailnet) line
 *
 * Every start binds 0.0.0.0, prints the loopback URL, and prints a verified
 * tailnet URL for a phone on mobile data. A loopback --host also keeps it local.
 *
 * Exit codes: 0 ok, 2 usage or invalid input, 3 runtime failure, 130 interrupt.
 *
 * Reuse in another project:
 *   serve-web --init
 * then commit scripts/serve.mjs; `pnpm dev` and `pnpm start` use it.
 */

import { createReadStream, existsSync } from 'node:fs';
import { execFileSync, spawn } from 'node:child_process';
import { access, chmod, copyFile, mkdir, readFile, stat, writeFile } from 'node:fs/promises';
import http from 'node:http';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const SELF_PATH = fileURLToPath(import.meta.url);
const DEFAULT_PORT = Number(process.env.SERVE_WEB_PORT ?? process.env.PORT ?? 3000);
const DEFAULT_HOST = process.env.SERVE_WEB_HOST ?? '0.0.0.0';
const DEFAULT_MAX_TRIES = 50;
const STATIC_DIRS = ['out', 'dist', 'build', 'public'];
const LOOPBACK_HOSTS = new Set(['127.0.0.1', 'localhost', '::1']);
const TAILNET_PROBE_MS = 30000;

const MIME_TYPES = new Map([
  ['.avif', 'image/avif'],
  ['.css', 'text/css; charset=utf-8'],
  ['.gif', 'image/gif'],
  ['.html', 'text/html; charset=utf-8'],
  ['.ico', 'image/x-icon'],
  ['.jpeg', 'image/jpeg'],
  ['.jpg', 'image/jpeg'],
  ['.js', 'text/javascript; charset=utf-8'],
  ['.json', 'application/json; charset=utf-8'],
  ['.map', 'application/json; charset=utf-8'],
  ['.mjs', 'text/javascript; charset=utf-8'],
  ['.mp3', 'audio/mpeg'],
  ['.mp4', 'video/mp4'],
  ['.pdf', 'application/pdf'],
  ['.png', 'image/png'],
  ['.svg', 'image/svg+xml'],
  ['.txt', 'text/plain; charset=utf-8'],
  ['.wasm', 'application/wasm'],
  ['.webm', 'video/webm'],
  ['.webp', 'image/webp'],
  ['.woff', 'font/woff'],
  ['.woff2', 'font/woff2'],
  ['.xml', 'application/xml; charset=utf-8'],
]);

const HELP_TEXT = `Usage:
  serve-web [auto|dev|static] [options]
  serve-web --init [--dir DIR] [--force]

Modes:
  auto       Serve out/index.html when it exists, otherwise run the dev script
  dev        Run the package.json "dev" script on the chosen port
  static     Serve out/, dist/, build/, public/, or the project root
  --init     Copy this wrapper to scripts/serve.mjs and add "dev"/"start" scripts

Options:
  -p, --port N        First port to try (default 3000, or SERVE_WEB_PORT/PORT)
  -H, --host HOST     Host to bind (default 0.0.0.0, or SERVE_WEB_HOST)
  --max-tries N       Ports to scan from --port (default 50)
  --strict-port       Fail when --port itself is busy instead of scanning
  --dir DIR           Project directory (default the current directory)
  --force             Overwrite scripts/serve.mjs and existing dev/start scripts on --init
  --tailscale         Print the tailnet URL and prove it answers (default)
  --no-tailscale      Skip the tailnet URL lookup and phone line
  --tailscale-serve   Also run "tailscale serve --bg PORT" and print the HTTPS URL
  --dry-run           Print the plan without starting anything
  --json              Print one machine-readable JSON line
  --plain             Plain text output without glyphs
  -h, --help          Show this help

Examples:
  serve-web
  serve-web --port 4317
  serve-web dev -- --port 4317
  serve-web --init
  serve-web --init --force
  serve-web --no-tailscale
  serve-web --dry-run --json

Exit codes:
  0  server started or setup finished
  2  bad arguments or invalid input
  3  runtime failure (missing build, missing project, no free port) or child failure
  130 interrupted
`;

class UsageError extends Error {}

class RuntimeFailure extends Error {
  constructor(message, status = 3) {
    super(message);
    this.status = status;
  }
}

function parseInteger(flag, rawValue, { min, max }) {
  const value = Number(rawValue);

  if (!Number.isInteger(value) || value < min || value > max) {
    throw new UsageError(`${flag} expects an integer between ${min} and ${max}, got "${rawValue}".`);
  }

  return value;
}

function parseArgs(argv) {
  const options = {
    mode: 'auto',
    port: DEFAULT_PORT,
    host: DEFAULT_HOST,
    maxTries: DEFAULT_MAX_TRIES,
    dir: process.cwd(),
    strictPort: false,
    init: false,
    force: false,
    tailscale: true,
    tailscaleServe: false,
    dryRun: false,
    json: false,
    plain: false,
    help: false,
    passthrough: [],
  };

  let index = 0;

  if (argv[0] && !argv[0].startsWith('-')) {
    options.mode = argv[0];
    index = 1;
  }

  if (!['auto', 'static', 'dev'].includes(options.mode)) {
    throw new UsageError(`Unknown mode "${options.mode}". Use "auto", "static" or "dev".`);
  }

  for (; index < argv.length; index += 1) {
    const arg = argv[index];

    if (arg === '--') {
      options.passthrough = argv.slice(index + 1);
      break;
    } else if (arg === '-h' || arg === '--help') {
      options.help = true;
    } else if (arg === '-p' || arg === '--port') {
      options.port = parseInteger(arg, argv[(index += 1)], { min: 1, max: 65535 });
    } else if (arg === '-H' || arg === '--host') {
      options.host = argv[(index += 1)];
    } else if (arg === '--max-tries') {
      options.maxTries = parseInteger(arg, argv[(index += 1)], { min: 1, max: 1000 });
    } else if (arg === '--dir') {
      options.dir = path.resolve(argv[(index += 1)] ?? '');
    } else if (arg === '--strict-port') {
      options.strictPort = true;
    } else if (arg === '--init') {
      options.init = true;
    } else if (arg === '--force') {
      options.force = true;
    } else if (arg === '--tailscale') {
      options.tailscale = true;
    } else if (arg === '--no-tailscale') {
      options.tailscale = false;
    } else if (arg === '--tailscale-serve') {
      options.tailscaleServe = true;
    } else if (arg === '--dry-run') {
      options.dryRun = true;
    } else if (arg === '--json') {
      options.json = true;
    } else if (arg === '--plain') {
      options.plain = true;
    } else {
      throw new UsageError(`Unknown argument "${arg}". Run with --help for usage.`);
    }
  }

  if (!options.host) {
    throw new UsageError('--host needs a value, such as 127.0.0.1.');
  }

  if (options.tailscale && LOOPBACK_HOSTS.has(options.host)) {
    options.tailscale = false;
  }

  if (options.init && options.tailscaleServe) {
    throw new UsageError('--init installs the wrapper; it does not serve. Drop --tailscale-serve.');
  }

  if (options.init && options.mode !== 'auto') {
    throw new UsageError('--init installs the wrapper; do not combine it with a mode.');
  }

  if (options.passthrough.length > 0 && options.mode === 'static') {
    throw new UsageError('Arguments after "--" only apply to dev mode.');
  }

  if (options.passthrough.length > 0 && options.mode === 'auto') {
    throw new UsageError('Pass "dev" before "--" to forward arguments to the dev script.');
  }

  return options;
}

function glyph(options, emoji, text) {
  return options.plain ? text : `${emoji} ${text}`;
}

function say(options, emoji, text) {
  console.log(glyph(options, emoji, text));
}

function warn(options, text) {
  console.error(glyph(options, '⚠️', text));
}

export function isPortFree({ port, host = DEFAULT_HOST }) {
  return new Promise((resolve) => {
    const probe = net.createServer();

    probe.unref();
    probe.once('error', () => resolve(false));
    probe.listen({ port, host, exclusive: true }, () => {
      probe.close(() => resolve(true));
    });
  });
}

export async function findFreePort({
  port = DEFAULT_PORT,
  host = DEFAULT_HOST,
  maxTries = DEFAULT_MAX_TRIES,
} = {}) {
  for (let offset = 0; offset < maxTries; offset += 1) {
    const candidate = port + offset;

    if (candidate > 65535) {
      break;
    }

    if (await isPortFree({ port: candidate, host })) {
      return candidate;
    }
  }

  const lastPort = Math.min(port + maxTries - 1, 65535);
  throw new RuntimeFailure(
    `No free port in ${port}-${lastPort} on ${host}. Free a port or pass a different --port.`,
  );
}

async function choosePort(options) {
  if (options.strictPort) {
    if (await isPortFree({ port: options.port, host: options.host })) {
      return options.port;
    }

    throw new RuntimeFailure(
      `Port ${options.port} on ${options.host} is already in use. Free it or drop --strict-port.`,
    );
  }

  return findFreePort(options);
}

function haveTailscale() {
  try {
    execFileSync('tailscale', ['version'], { stdio: 'ignore' });
    return true;
  } catch (error) {
    return false;
  }
}

export function tailnetIPv4() {
  if (!haveTailscale()) {
    return null;
  }

  try {
    const output = execFileSync('tailscale', ['ip', '-4'], {
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'ignore'],
    });

    return output.split(/\s+/).filter(Boolean)[0] ?? null;
  } catch (error) {
    return null;
  }
}

function tailnetHttpsUrl() {
  try {
    const output = execFileSync('tailscale', ['status', '--json'], {
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'ignore'],
    });
    const dnsName = JSON.parse(output)?.Self?.DNSName;

    return dnsName ? `https://${dnsName.replace(/\.$/, '')}/` : null;
  } catch (error) {
    return null;
  }
}

function localHost(host) {
  return host === '0.0.0.0' || host === '::' ? '127.0.0.1' : host;
}

function urlLinks(options, port) {
  const links = { local: `http://${localHost(options.host)}:${port}` };

  if (options.tailscale) {
    const ip = tailnetIPv4();
    links.tailnet = ip ? `http://${ip}:${port}` : null;
  }

  if (options.tailscaleServe) {
    links.https = tailnetHttpsUrl();
  }

  return links;
}

async function probeUrl(url, timeoutMs = TAILNET_PROBE_MS) {
  const deadline = Date.now() + timeoutMs;

  do {
    try {
      const response = await fetch(url, {
        redirect: 'manual',
        signal: AbortSignal.timeout(2000),
      });

      return response.status;
    } catch (error) {
      await new Promise((resolve) => setTimeout(resolve, 400));
    }
  } while (Date.now() < deadline);

  return null;
}

function announce(options, port, extra = {}) {
  const links = urlLinks(options, port);
  const payload = {
    ok: true,
    host: options.host,
    port,
    url: links.local,
    tailnetUrl: links.tailnet ?? null,
    serveUrl: links.https ?? null,
    ...extra,
  };

  if (options.json) {
    console.log(JSON.stringify(payload));
    return links;
  }

  say(options, '🌐', `Open ${links.local}`);

  if (links.tailnet) {
    say(options, '📱', `Phone (tailnet): ${links.tailnet}`);
  } else if (options.tailscale) {
    warn(options, 'Tailscale is not connected; phone URL unavailable. Run "tailscale status".');
  } else {
    say(options, '📱', 'Tailnet link off (--no-tailscale or a loopback --host).');
  }

  if (links.https) {
    say(options, '🔒', `Tailnet HTTPS: ${links.https}`);
  }

  return links;
}

async function finishTailnet(options, port, links) {
  if (options.tailscaleServe) {
    try {
      execFileSync('tailscale', ['serve', '--bg', String(port)], {
        encoding: 'utf8',
        stdio: ['ignore', 'pipe', 'pipe'],
      });
    } catch (error) {
      const detail = (error.stderr ?? '').toString().trim() || error.message;

      warn(options, `tailscale serve failed: ${detail}`);
    }
  }

  if (!options.tailscale) {
    return;
  }

  const localProbe = options.host === '0.0.0.0' ? `http://127.0.0.1:${port}/` : `${links.local}/`;
  const localStatus = await probeUrl(localProbe);

  if (localStatus === null) {
    warn(options, `Local URL did not answer: ${localProbe}. Check the server output.`);
    return;
  }

  if (!links.tailnet) {
    return;
  }

  const tailnetStatus = await probeUrl(`${links.tailnet}/`);

  if (tailnetStatus === null) {
    warn(options, `Tailnet URL did not answer: ${links.tailnet}/. Check the bind, firewall and "tailscale status".`);
    return;
  }

  if (!options.json) {
    say(options, '📱', `Tailnet reached: ${links.tailnet}/ -> HTTP ${tailnetStatus}`);
  }
}

async function fileExists(filePath) {
  try {
    await access(filePath);
    return true;
  } catch (error) {
    return false;
  }
}

async function readJson(filePath) {
  try {
    return JSON.parse(await readFile(filePath, 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') {
      return null;
    }

    throw new RuntimeFailure(`Cannot read ${filePath}: ${error.message}`);
  }
}

async function resolveStaticDir(projectDir) {
  for (const name of STATIC_DIRS) {
    const candidate = path.join(projectDir, name);

    if (await fileExists(path.join(candidate, 'index.html'))) {
      return candidate;
    }
  }

  if (await fileExists(path.join(projectDir, 'index.html'))) {
    return projectDir;
  }

  return null;
}

function detectPackageManager(projectDir) {
  const lockfiles = [
    ['pnpm', 'pnpm-lock.yaml'],
    ['bun', 'bun.lock'],
    ['bun', 'bun.lockb'],
    ['yarn', 'yarn.lock'],
    ['npm', 'package-lock.json'],
  ];

  for (const [manager, lockfile] of lockfiles) {
    if (existsSync(path.join(projectDir, lockfile))) {
      return manager;
    }
  }

  return 'npm';
}

function devCommand({ manager, projectDir, packageJson, port, host, passthrough }) {
  const script = packageJson?.scripts?.dev;

  if (!script) {
    return null;
  }

  const deps = {
    ...(packageJson.dependencies ?? {}),
    ...(packageJson.devDependencies ?? {}),
  };
  const isNext = Boolean(deps.next) || existsSync(path.join(projectDir, 'next.config.js'))
    || existsSync(path.join(projectDir, 'next.config.mjs'))
    || existsSync(path.join(projectDir, 'next.config.ts'));
  const isViteFamily = ['vite', 'astro', '@sveltejs/kit', 'nuxt'].some((name) => deps[name]);
  const args = ['run', 'dev'];

  if (isNext) {
    args.push('--', '-p', String(port), '-H', host, ...passthrough);
  } else if (isViteFamily) {
    args.push('--', '--port', String(port), '--host', host, ...passthrough);
  } else if (passthrough.length > 0) {
    args.push('--', ...passthrough);
  }

  return { manager, args, env: { PORT: String(port), HOST: host } };
}

function getContentType(filePath) {
  return MIME_TYPES.get(path.extname(filePath).toLowerCase()) ?? 'application/octet-stream';
}

function makePathResolver(rootDir) {
  return async function resolveRequestPath(requestPathname) {
    let sanitizedPath = '/';

    try {
      sanitizedPath = decodeURIComponent(requestPathname.split('?')[0]);
    } catch (error) {
      return null;
    }

    const relativePath = sanitizedPath === '/' ? 'index.html' : sanitizedPath.replace(/^\/+/, '');
    const candidatePath = path.join(rootDir, relativePath);
    const relativeToRoot = path.relative(rootDir, candidatePath);

    if (relativeToRoot.startsWith('..') || path.isAbsolute(relativeToRoot)) {
      return null;
    }

    try {
      const candidateStats = await stat(candidatePath);

      if (candidateStats.isFile()) {
        return candidatePath;
      }

      if (candidateStats.isDirectory()) {
        const indexPath = path.join(candidatePath, 'index.html');

        await access(indexPath);
        return indexPath;
      }
    } catch (error) {
      if (!path.extname(candidatePath)) {
        const htmlPath = `${candidatePath}.html`;

        try {
          await access(htmlPath);
          return htmlPath;
        } catch (htmlError) {
          return null;
        }
      }

      return null;
    }

    return null;
  };
}

async function serveStatic(options, port, staticDir) {
  const resolveRequestPath = makePathResolver(staticDir);
  const server = http.createServer(async (request, response) => {
    const resolvedPath = await resolveRequestPath(request.url ?? '/');

    if (!resolvedPath) {
      const notFoundPath = path.join(staticDir, '404.html');

      try {
        const notFoundHtml = await readFile(notFoundPath, 'utf8');
        response.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
        response.end(notFoundHtml);
      } catch (error) {
        response.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
        response.end('Not found');
      }

      return;
    }

    response.writeHead(200, {
      'Content-Type': getContentType(resolvedPath),
      'Cache-Control': 'no-cache',
    });

    if (request.method === 'HEAD') {
      response.end();
      return;
    }

    createReadStream(resolvedPath).pipe(response);
  });

  server.on('error', (error) => {
    console.error(glyph(options, '❌', `Static server failed on ${options.host}:${port}: ${error.message}`));
    process.exit(3);
  });

  await new Promise((resolve, reject) => {
    server.listen(port, options.host, resolve);
    server.once('error', reject);
  });

  if (!options.json) {
    say(options, '🚀', `Serving ${staticDir}`);
  }
  const links = announce(options, port, { mode: 'static', staticDir });

  await finishTailnet(options, port, links);
}

function startDev(options, port, command) {
  const bin = command.manager === 'npm' ? 'npm' : command.manager;
  const child = spawn(bin, command.args, {
    cwd: options.dir,
    env: { ...process.env, ...command.env },
    stdio: 'inherit',
  });

  if (!options.json) {
    say(options, '🚀', `Starting ${bin} ${command.args.join(' ')} in ${options.dir}`);
  }
  const links = announce(options, port, {
    mode: 'dev',
    command: `${bin} ${command.args.join(' ')}`,
  });
  void finishTailnet(options, port, links).catch((error) => warn(options, error.message));

  const forward = (signal) => {
    if (!child.killed) {
      child.kill(signal);
    }
  };

  for (const signal of ['SIGINT', 'SIGTERM', 'SIGHUP']) {
    process.once(signal, () => forward(signal));
  }

  child.once('error', (error) => {
    console.error(glyph(options, '❌', `Could not start ${bin}: ${error.message}`));
    process.exit(3);
  });

  child.once('exit', (code, signal) => {
    if (signal) {
      process.kill(process.pid, signal);
      return;
    }

    process.exit(code ?? 3);
  });
}

function reportPlan(options, plan) {
  if (options.json) {
    console.log(JSON.stringify({ ok: true, ...plan }));
    return;
  }

  say(options, '🔎', `Project: ${plan.dir}`);
  say(options, '🔎', `Mode: ${plan.mode}`);
  say(options, '🌐', `URL: ${plan.url}`);

  if (plan.tailnetUrl) {
    say(options, '📱', `Tailnet URL: ${plan.tailnetUrl}`);
  } else if (options.tailscale) {
    warn(options, 'Tailscale is not connected; no tailnet URL in this plan.');
  } else {
    say(options, '📱', 'Tailnet link off (--no-tailscale or a loopback --host).');
  }

  if (plan.serveUrl) {
    say(options, '🔒', `Tailnet HTTPS: ${plan.serveUrl}`);
  }

  if (plan.staticDir) {
    say(options, '🔎', `Static directory: ${plan.staticDir}`);
  }

  if (plan.command) {
    say(options, '🔎', `Command: ${plan.command}`);
  }
}

const WRAPPER_SCRIPTS = {
  dev: 'node scripts/serve.mjs dev',
  start: 'node scripts/serve.mjs static',
};

async function detectIndent(packagePath) {
  const raw = await readFile(packagePath, 'utf8');
  const match = raw.match(/^\{\s*\n([ \t]+)/);

  return match ? match[1] : '  ';
}

function reportInstallPlan(options, { projectDir, changes, notes }) {
  for (const note of notes) {
    warn(options, note);
  }

  if (options.json) {
    console.log(JSON.stringify({ ok: true, dir: projectDir, dryRun: options.dryRun, changes, notes }));
    return;
  }

  say(options, options.dryRun ? '🔎' : '✅', `${options.dryRun ? 'Dry run: nothing written in' : 'serve-web installed in'} ${projectDir}`);

  for (const change of changes) {
    say(options, '•', change);
  }

  say(options, '➡️', 'Run: pnpm dev  or  pnpm start');
}

async function installWrapper(options) {
  const projectDir = options.dir;
  const scriptsDir = path.join(projectDir, 'scripts');
  const target = path.join(scriptsDir, 'serve.mjs');
  const packagePath = path.join(projectDir, 'package.json');
  const changes = [];
  const notes = [];

  await access(projectDir).catch(() => {
    throw new RuntimeFailure(`Project directory does not exist: ${projectDir}`);
  });

  const installed = await fileExists(target);
  const identical = installed
    && Buffer.compare(await readFile(target), await readFile(SELF_PATH)) === 0;

  if (installed && !identical) {
    if (!options.force) {
      throw new RuntimeFailure(
        `${target} already exists and differs. Re-run with --force to overwrite it.`,
      );
    }

    changes.push('overwrite scripts/serve.mjs');
  } else if (installed) {
    changes.push('scripts/serve.mjs already installed');
  } else {
    changes.push('install scripts/serve.mjs');
  }

  const packageJson = await readJson(packagePath);
  let scriptsChanged = false;

  if (packageJson) {
    const scripts = { ...(packageJson.scripts ?? {}) };

    for (const [name, command] of Object.entries(WRAPPER_SCRIPTS)) {
      if (scripts[name] === command) {
        notes.push(`package.json "${name}" already wired`);
        continue;
      }

      if (scripts[name] && !options.force) {
        notes.push(`kept existing "${name}": ${scripts[name]} (re-run with --force to replace it)`);
        continue;
      }

      scripts[name] = command;
      changes.push(`set package.json "${name}"`);
      scriptsChanged = true;
    }

    if (scriptsChanged) {
      packageJson.scripts = scripts;
    }
  } else {
    notes.push(`no package.json in ${projectDir}; installing the wrapper alone`);
  }

  if (!options.dryRun) {
    if (!installed || !identical) {
      await mkdir(scriptsDir, { recursive: true });
      await copyFile(SELF_PATH, target);
      const targetStat = await stat(target);

      if ((targetStat.mode & 0o111) !== 0o111) {
        await chmod(target, targetStat.mode | 0o111);
      }
    }

    if (scriptsChanged) {
      const indent = await detectIndent(packagePath);

      await writeFile(packagePath, `${JSON.stringify(packageJson, null, indent)}\n`);
    }
  }

  reportInstallPlan(options, { projectDir, changes, notes });
}

async function planAndServe(options) {
  let mode = options.mode;
  let staticDir = null;
  let packageJson = null;
  let command = null;

  await access(options.dir).catch(() => {
    throw new RuntimeFailure(`Project directory does not exist: ${options.dir}`);
  });

  if (mode === 'auto') {
    staticDir = await resolveStaticDir(options.dir);
    mode = staticDir ? 'static' : 'dev';
  } else if (mode === 'static') {
    staticDir = await resolveStaticDir(options.dir);

    if (!staticDir) {
      throw new RuntimeFailure(
        `No static build in ${options.dir}. Looked for ${STATIC_DIRS.join('/index.html, ')}/index.html and index.html. Run the build first.`,
      );
    }
  }

  const port = await choosePort(options);

  if (mode === 'dev') {
    packageJson = await readJson(path.join(options.dir, 'package.json'));

    if (!packageJson) {
      throw new RuntimeFailure(`No package.json in ${options.dir}. Run "serve-web static" for a plain build.`);
    }

    const manager = detectPackageManager(options.dir);
    command = devCommand({
      manager,
      projectDir: options.dir,
      packageJson,
      port,
      host: options.host,
      passthrough: options.passthrough,
    });

    if (!command) {
      throw new RuntimeFailure(`package.json has no "dev" script in ${options.dir}. Add one or run "serve-web static".`);
    }
  }

  if (port !== options.port && !options.json) {
    say(options, '🔎', `Port ${options.port} is busy, using ${port}.`);
  }

  const tailnetIp = options.tailscale ? tailnetIPv4() : null;

  const plan = {
    mode,
    dir: options.dir,
    host: options.host,
    port,
    url: `http://${localHost(options.host)}:${port}`,
    tailnetUrl: tailnetIp ? `http://${tailnetIp}:${port}` : null,
    serveUrl: options.tailscaleServe ? tailnetHttpsUrl() : null,
    staticDir: staticDir ? path.relative(options.dir, staticDir) || '.' : null,
    command: command ? `${command.manager} ${command.args.join(' ')}` : null,
  };

  if (options.dryRun) {
    reportPlan(options, plan);
    return;
  }

  if (mode === 'static') {
    await serveStatic(options, port, staticDir);
    return;
  }

  startDev(options, port, command);
}

async function main(argv) {
  let options;

  try {
    options = parseArgs(argv);
  } catch (error) {
    if (error instanceof UsageError) {
      console.error(error.message);
      return 2;
    }

    throw error;
  }

  if (options.help) {
    console.log(HELP_TEXT);
    return 0;
  }

  try {
    if (options.init) {
      await installWrapper(options);
      return 0;
    }

    await planAndServe(options);
    return 0;
  } catch (error) {
    console.error(glyph(options, '❌', error.message));
    return error.status ?? 3;
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const status = await main(process.argv.slice(2));

  if (status !== 0) {
    process.exit(status);
  }
}
