const { spawn, execSync } = require("child_process");
const path = require("path");

const parentDir = path.resolve(__dirname, "..", "..", "..");
const PORT = 8800;

function freePort(port) {
  const isWin = process.platform === "win32";
  try {
    if (isWin) {
      execSync(
        `powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort ${port} -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }"`,
        { stdio: "ignore" }
      );
    } else {
      execSync(`lsof -ti:${port} | xargs kill -9 2>/dev/null || true`, { stdio: "ignore" });
    }
  } catch (_) {}
}

freePort(PORT);
setTimeout(() => {}, 400);
const isWin = process.platform === "win32";
const venvScripts = path.join(parentDir, ".venv", isWin ? "Scripts" : "bin");
const spotdlExe = path.join(venvScripts, isWin ? "spotdl.exe" : "spotdl");
const pythonExe = path.join(venvScripts, isWin ? "python.exe" : "python");

const fs = require("fs");
const spotdlPath = fs.existsSync(spotdlExe) ? spotdlExe : null;
const pythonPath = fs.existsSync(pythonExe) ? pythonExe : null;

const args = ["web", "--api-only", "--audio", "piped", "youtube", "--user-auth"];
const opts = { cwd: parentDir, stdio: "inherit", shell: false };

function runBackend(cmd, cmdArgs) {
  const child = spawn(cmd, cmdArgs, opts);

  child.on("error", (err) => {
    console.error("Failed to start spotdl:", err.message);
    process.exit(1);
  });

  child.on("exit", (code) => {
    process.exit(code ?? 0);
  });

  const forwardSignal = (signal) => {
    if (!child.killed) {
      child.kill(signal);
    }
  };

  process.on("SIGINT", () => forwardSignal("SIGINT"));
  process.on("SIGTERM", () => forwardSignal("SIGTERM"));
}

if (pythonPath) {
  runBackend(pythonPath, ["-m", "spotdl", ...args]);
} else if (spotdlPath) {
  runBackend(spotdlPath, args);
} else {
  console.error("No spotdl or python found in", venvScripts);
  process.exit(1);
}
