"""Revisiones del plan (todas pasivas, solo en sitios con autorización):

- disponibilidad(url): estado HTTP y tiempo de respuesta.
- tls(dominio): días que faltan para que caduque la conexión segura (handshake TLS normal, como un navegador).
- seguridad_pasiva(url): cabeceras de protección, archivos expuestos comunes (.env, copias de wp-config, .git, readme.html),
  listado de usuarios por la API de WordPress y versión de WordPress anunciada frente a la última publicada.
- dmarc(dominio): política DMARC por DNS sobre HTTPS (Cloudflare).
- accesibilidad(urls): axe-core (WCAG 2.2 AA) en las plantillas clave, con Playwright (motor de PP1).
Nada de escaneo de puertos, fuerza bruta ni pruebas de intrusión."""
from __future__ import annotations

import json
import re
import socket
import ssl
import time
import urllib.request

from .entorno import get

CABECERAS = {"content-security-policy": "CSP", "strict-transport-security": "HSTS", "x-content-type-options": "X-Content-Type-Options",
             "referrer-policy": "Referrer-Policy", "permissions-policy": "Permissions-Policy"}
EXPUESTOS = ["/.env", "/wp-config.php.bak", "/wp-config.php~", "/.git/HEAD", "/readme.html", "/wp-content/debug.log", "/xmlrpc.php"]


def disponibilidad(url: str) -> dict:
    estado, _, _, ms = get(url)
    return {"url": url, "estado": estado, "ms": ms, "ok": estado == 200}


def tls(dominio: str) -> dict:
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((dominio, 443), timeout=10) as s, ctx.wrap_socket(s, server_hostname=dominio) as t:
            fin = ssl.cert_time_to_seconds(t.getpeercert()["notAfter"])
        dias = int((fin - time.time()) // 86400)
        return {"dominio": dominio, "dias_restantes": dias, "ok": dias >= 14}
    except Exception as e:
        return {"dominio": dominio, "error": str(e)[:120], "ok": False}


def _ultima_wordpress() -> str | None:
    try:
        with urllib.request.urlopen("https://api.wordpress.org/core/version-check/1.7/", timeout=15) as r:
            return json.load(r)["offers"][0]["current"]
    except Exception:
        return None


def seguridad_pasiva(url: str, es_wordpress: bool = True) -> dict:
    estado, html, cab, _ = get(url)
    cab = {k.lower(): v for k, v in cab.items()}
    faltan = [n for k, n in CABECERAS.items() if k not in cab]
    if "x-frame-options" not in cab and "frame-ancestors" not in cab.get("content-security-policy", ""):
        faltan.append("X-Frame-Options / frame-ancestors")
    if url.startswith("http://"):
        faltan = [f for f in faltan if f != "HSTS"]     # HSTS solo aplica con HTTPS
    expuestos = []
    for ruta in EXPUESTOS:
        e, cuerpo, _, _ = get(url.rstrip("/") + ruta, timeout=10)
        if ruta == "/xmlrpc.php":   # responde 405 a GET; se reconoce por su texto
            if "XML-RPC server accepts POST requests only" in cuerpo:
                expuestos.append(ruta)
        elif e == 200:
            expuestos.append(ruta)
    out = {"url": url, "cabeceras_que_faltan": faltan, "archivos_expuestos": expuestos}
    if es_wordpress:
        e, cuerpo, _, _ = get(url.rstrip("/") + "/wp-json/wp/v2/users", timeout=10)
        out["lista_de_usuarios_publica"] = e == 200 and cuerpo.strip().startswith("[") and '"slug"' in cuerpo
        m = re.search(r'<meta name="generator" content="WordPress ([\d.]+)"', html)
        out["version_anunciada"] = m.group(1) if m else None
        out["ultima_version"] = _ultima_wordpress()
        out["desactualizado"] = bool(out["version_anunciada"] and out["ultima_version"] and out["version_anunciada"] != out["ultima_version"])
    return out


def dmarc(dominio: str) -> dict:
    if dominio.endswith((".test", ".localhost")) or dominio == "localhost":
        return {"dominio": dominio, "politica": None, "nota": "dominio de prueba: no aplica"}
    try:
        req = urllib.request.Request(f"https://cloudflare-dns.com/dns-query?name=_dmarc.{dominio}&type=TXT", headers={"Accept": "application/dns-json"})
        with urllib.request.urlopen(req, timeout=15) as r:
            datos = json.load(r)
        txt = " ".join(a["data"].strip('"') for a in datos.get("Answer", []) if "v=DMARC1" in a["data"])
        m = re.search(r"\bp=(none|quarantine|reject)", txt)
        return {"dominio": dominio, "politica": m.group(1) if m else None, "ok": bool(m and m.group(1) in ("quarantine", "reject"))}
    except Exception as e:
        return {"dominio": dominio, "error": str(e)[:120], "ok": False}


def accesibilidad(urls: list[str]) -> dict:
    from axe_playwright_python.sync_playwright import Axe
    from playwright.sync_api import sync_playwright
    tags = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
    res, axe = {}, Axe()
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        for u in urls:
            pg.goto(u, wait_until="networkidle")
            v = axe.run(pg, options={"runOnly": {"type": "tag", "values": tags}}).response["violations"]
            res[u] = [{"id": x["id"], "impacto": x["impact"], "nodos": len(x["nodes"]), "ayuda": x["help"]} for x in v]
        b.close()
    todos = [x for v in res.values() for x in v]
    por_impacto = {i: sum(x["nodos"] for x in todos if x["impacto"] == i) for i in ("critical", "serious", "moderate", "minor")}
    return {"paginas": res, "nodos_por_impacto": por_impacto, "total_nodos": sum(por_impacto.values())}
