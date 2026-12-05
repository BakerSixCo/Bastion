"""Run one command while a local llama.cpp server (Arc GPU, Vulkan) serves a model on 127.0.0.1, then stop the server.

  python -I tools/gpu/with_llama_server.py --model tools/kit/pc-eval/models/Qwen2.5-14B-Instruct-Q4_K_M.gguf \
      --alias qwen2.5-14b -- python -I -B some_job.py --endpoint http://127.0.0.1:8080/v1/chat/completions

For GPU queue jobs whose script talks to a local OpenAI-style endpoint (Lane B's context_queue.py draft). The server
listens on 127.0.0.1 only and this wrapper makes no other network use. Exit code: the command's, or 1 if the server
never became healthy. The server is always stopped, also when the command fails or is interrupted.
"""
import argparse
import pathlib
import subprocess
import sys
import time
from urllib.request import ProxyHandler, build_opener

ROOT = pathlib.Path(__file__).resolve().parents[2]
LLAMA = ROOT / "tools" / "kit" / "pc-eval" / "llama-vulkan" / "llama-server.exe"


def healthy(port):
    try:
        with build_opener(ProxyHandler({})).open(f"http://127.0.0.1:{port}/health", timeout=3) as r:
            return r.status == 200
    except OSError:
        return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, type=pathlib.Path)
    ap.add_argument("--alias", default=None, help="model name the server reports (the job's --model value)")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--ctx", type=int, default=8192)
    ap.add_argument("cmd", nargs=argparse.REMAINDER, help="-- then the command to run")
    a = ap.parse_args()
    cmd = a.cmd[1:] if a.cmd[:1] == ["--"] else a.cmd
    if not cmd:
        ap.error("give the command after --")
    model = a.model if a.model.is_absolute() else ROOT / a.model
    if not LLAMA.exists() or not model.exists():
        print(f"missing: {LLAMA if not LLAMA.exists() else model}", flush=True)
        return 1
    if healthy(a.port):
        print(f"port {a.port} already serves something; stop it first", flush=True)
        return 1
    args = [str(LLAMA), "-m", str(model), "-c", str(a.ctx), "-t", "4", "--host", "127.0.0.1", "--port", str(a.port),
            "-ngl", "99", "-np", "1", "--jinja", "--no-webui"]
    if a.alias:
        args += ["--alias", a.alias]
    srv = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(300):
            if healthy(a.port):
                break
            if srv.poll() is not None:
                print(f"llama-server exited ({srv.returncode}) before it was healthy", flush=True)
                return 1
            time.sleep(1)
        else:
            print("llama-server did not become healthy in 300 s", flush=True)
            return 1
        print(f"llama-server ready on 127.0.0.1:{a.port} with {model.name}", flush=True)
        cmd = [sys.executable if c == "{python}" else c for c in cmd]
        return subprocess.run(cmd, cwd=ROOT).returncode
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=30)
        except subprocess.TimeoutExpired:
            srv.kill()


if __name__ == "__main__":
    sys.exit(main())
