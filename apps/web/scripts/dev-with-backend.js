const { spawn } = require("child_process");
const http = require("http");
const path = require("path");

const webRoot = path.resolve(__dirname, "..");
const projectRoot = path.resolve(webRoot, "..", "..");
const backendUrl = process.env.SKYMATE_BACKEND_URL || "http://127.0.0.1:8000";
const healthUrl = new URL("/api/health", backendUrl);
const children = [];
let stopping = false;

function checkBackend() {
  return new Promise((resolve) => {
    const req = http.get(healthUrl, (res) => {
      res.resume();
      resolve(res.statusCode === 200);
    });
    req.setTimeout(700, () => { req.destroy(); resolve(false); });
    req.on("error", () => resolve(false));
  });
}

function wait(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function main() {
  const alreadyRunning = await checkBackend();
  if (alreadyRunning) {
    console.log(`[SkyMate] Reusing API at ${backendUrl}`);
  } else if (backendUrl === "http://127.0.0.1:8000") {
    const backendPath = path.join(projectRoot, "backend", "app", "server_flask.py");
    const python = process.env.PYTHON || "python";
    const api = spawn(python, ["-u", backendPath], {
      cwd: projectRoot,
      stdio: "inherit",
      windowsHide: true,
    });
    children.push(api);
    let apiExited = false;
    api.once("exit", () => { apiExited = true; });

    let ready = false;
    for (let attempt = 0; attempt < 60 && !apiExited; attempt += 1) {
      await wait(250);
      if (await checkBackend()) { ready = true; break; }
    }
    if (ready) console.log(`[SkyMate] Flask API ready at ${backendUrl}`);
    else console.warn("[SkyMate] API did not become ready; local browser fallback will remain available.");
  } else {
    console.warn(`[SkyMate] Could not reach configured API at ${backendUrl}; local browser fallback will remain available.`);
  }

  if (stopping) return;
  const isWindows = process.platform === "win32";
  const command = isWindows ? "npm.cmd" : "npm";
  const next = spawn(command, ["run", "dev:next"], {
    cwd: webRoot,
    stdio: "inherit",
    shell: isWindows,
    windowsHide: true,
  });
  children.push(next);
  next.once("error", (error) => {
    console.error(`[SkyMate] Could not start Next.js: ${error.message}`);
    shutdown(1);
  });
  next.once("exit", (code) => shutdown(code || 0));
}

function shutdown(code = 0) {
  if (stopping) return;
  stopping = true;
  for (const child of children) {
    if (child.exitCode === null && !child.killed) child.kill();
  }
  process.exitCode = code;
}

process.on("SIGINT", () => shutdown(0));
process.on("SIGTERM", () => shutdown(0));
main().catch((error) => {
  console.error(`[SkyMate] Development startup failed: ${error.message}`);
  shutdown(1);
});
