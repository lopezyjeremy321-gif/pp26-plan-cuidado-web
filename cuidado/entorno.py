"""Acceso a los dos entornos del demo (prod y staging) con wp-cli en Docker, y utilidades HTTP."""
from __future__ import annotations

import os
import secrets
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URLS = {"prod": "http://localhost:8081", "staging": "http://localhost:8082"}
TITULO = "Clínica Veterinaria Sosúa (demo)"


def env() -> dict:
    """Lee .env; si no existe lo crea con contraseñas aleatorias (no van a git ni a la salida)."""
    p = ROOT / ".env"
    if not p.exists():
        p.write_text(f"DB_PASS={secrets.token_urlsafe(18)}\nDB_ROOT={secrets.token_urlsafe(18)}\nWP_ADMIN_PASS={secrets.token_urlsafe(18)}\n", encoding="utf-8")
    return dict(l.split("=", 1) for l in p.read_text(encoding="utf-8").split() if "=" in l)


def compose(*args, check=True, capture=True) -> subprocess.CompletedProcess:
    return subprocess.run(["docker", "compose", *args], cwd=ROOT, check=check, capture_output=capture, text=True, env={**os.environ, **env()})


def wp(entorno: str, *args, check=True) -> str:
    r = compose("--profile", "cli", "run", "--rm", "-T", f"cli_{entorno}", "wp", *args, check=False)
    if check and r.returncode != 0:
        raise RuntimeError(f"wp {' '.join(args)} ({entorno}) falló: {r.stderr.strip()[-400:]}")
    return r.stdout.strip()


def sh(entorno: str, comando: str, check=True) -> str:
    r = compose("--profile", "cli", "run", "--rm", "-T", "--entrypoint", "sh", f"cli_{entorno}", "-c", comando, check=False)
    if check and r.returncode != 0:
        raise RuntimeError(f"sh ({entorno}) falló: {r.stderr.strip()[-400:]}")
    return r.stdout.strip()


def get(url: str, timeout: int = 20) -> tuple[int, str, dict, float]:
    t0 = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "plan-cuidado-demo"}), timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace"), dict(r.headers), round((time.time() - t0) * 1000)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), dict(e.headers), round((time.time() - t0) * 1000)
    except Exception as e:  # sin respuesta
        return 0, str(e), {}, round((time.time() - t0) * 1000)


def esperar(url: str, segundos: int = 180) -> bool:
    fin = time.time() + segundos
    while time.time() < fin:
        if get(url, timeout=5)[0] in (200, 302):
            return True
        time.sleep(3)
    return False
