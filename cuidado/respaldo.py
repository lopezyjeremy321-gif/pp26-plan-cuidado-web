"""Copias de seguridad y restauración.

respaldar(entorno)       → respaldos/<fecha>-<entorno>/{db.sql, sitio.tgz, manifiesto.json} (sitio.tgz = TODO el WordPress: núcleo, plugins, temas y subidas). En el demo «fuera del servidor»
                           es una carpeta del anfitrión fuera de los contenedores; en clientes reales, almacenamiento externo cifrado.
restaurar(copia, destino) → importa la base, repone todos los archivos y corrige las URL si el destino es otro entorno.
probar_restauracion(copia) → restaura en STAGING y comprueba que el sitio responde con el mismo título, páginas y entradas."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

from .entorno import ROOT, TITULO, URLS, get, sh, wp

RESPALDOS = ROOT / "respaldos"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def conteos(entorno: str) -> dict:
    return {"paginas": len(wp(entorno, "post", "list", "--post_type=page", "--post_status=publish", "--format=ids").split()),
            "entradas": len(wp(entorno, "post", "list", "--post_type=post", "--post_status=publish", "--format=ids").split()),
            "plugins": wp(entorno, "plugin", "list", "--fields=name,version", "--format=json")}


def respaldar(entorno: str, etiqueta: str = "") -> Path:
    nombre = time.strftime("%Y%m%d-%H%M%S") + f"-{entorno}" + (f"-{etiqueta}" if etiqueta else "")
    d = RESPALDOS / nombre
    d.mkdir(parents=True, exist_ok=True)
    wp(entorno, "db", "export", f"/respaldos/{nombre}/db.sql", "--quiet")
    sh(entorno, f"tar czf /respaldos/{nombre}/sitio.tgz -C /var/www/html .")
    man = {"entorno": entorno, "url": URLS[entorno], "fecha": time.strftime("%Y-%m-%dT%H:%M:%S"), **conteos(entorno),
           "archivos": {f: {"bytes": (d / f).stat().st_size, "sha256": _sha(d / f)} for f in ("db.sql", "sitio.tgz")}}
    (d / "manifiesto.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


def verificar_integridad(copia: Path) -> bool:
    man = json.loads((copia / "manifiesto.json").read_text(encoding="utf-8"))
    return all(_sha(copia / f) == v["sha256"] for f, v in man["archivos"].items())


def restaurar(copia: Path, destino: str):
    if not verificar_integridad(copia):
        raise RuntimeError(f"La copia {copia.name} no pasa la comprobación SHA-256: no se restaura.")
    man = json.loads((copia / "manifiesto.json").read_text(encoding="utf-8"))
    wp(destino, "db", "import", f"/respaldos/{copia.name}/db.sql", "--quiet")
    sh(destino, f"find /var/www/html -mindepth 1 -delete && tar xzf /respaldos/{copia.name}/sitio.tgz -C /var/www/html")
    if man["url"] != URLS[destino]:
        wp(destino, "search-replace", man["url"], URLS[destino], "--all-tables", "--quiet")
    wp(destino, "cache", "flush", check=False)


def probar_restauracion(copia: Path) -> dict:
    """Restaura la copia de producción en staging y compara con lo que dice el manifiesto."""
    man = json.loads((copia / "manifiesto.json").read_text(encoding="utf-8"))
    t0 = time.time()
    restaurar(copia, "staging")
    minutos = round((time.time() - t0) / 60, 2)
    estado, html, _, _ = get(URLS["staging"] + "/")
    estado_pag, html_pag, _, _ = get(URLS["staging"] + "/servicios/")
    c = conteos("staging")
    ok = {"responde_200": estado == 200, "titulo": TITULO in html, "pagina_servicios": estado_pag == 200 and "Consultas y vacunas" in html_pag,
          "mismas_paginas": c["paginas"] == man["paginas"], "mismas_entradas": c["entradas"] == man["entradas"], "integridad_sha256": True}
    return {"copia": copia.name, "minutos": minutos, "comprobaciones": ok, "exito": all(ok.values())}
