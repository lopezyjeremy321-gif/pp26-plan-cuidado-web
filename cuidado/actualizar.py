"""Actualizaciones con staging primero y vuelta atrás automática.

Flujo de actualizar():
1. Copia de producción.  2. Producción se clona en staging.  3. Se actualiza staging (plugins, temas, núcleo menor).
4. Prueba de humo en staging (páginas clave responden 200, sin error fatal, título correcto).
5. Si staging falla → producción NO se toca.  6. Si pasa → copia nueva de producción, se actualiza producción, prueba de humo.
7. Si producción falla → se restaura la copia previa (vuelta atrás) y se comprueba que vuelve a funcionar.

simular_fallo="staging"|"prod" deja un mu-plugin roto (como un plugin que rompe al actualizar) para PROBAR la vuelta atrás."""
from __future__ import annotations

import json
import time

from .entorno import TITULO, URLS, get, sh, wp
from .respaldo import respaldar, restaurar

RUTAS_CLAVE = ["/", "/servicios/", "/citas/", "/contacto/"]
ROTO = "<?php\\nnonexistent_function_from_bad_update();\\n"


def humo(entorno: str) -> dict:
    fallos = []
    for r in RUTAS_CLAVE:
        estado, html, _, _ = get(URLS[entorno] + r)
        if estado != 200:
            fallos.append(f"{r}: HTTP {estado}")
        elif "critical error" in html.lower() or "fatal error" in html.lower() or "error crítico" in html.lower():
            fallos.append(f"{r}: error fatal en la página")
        elif r == "/" and TITULO not in html:
            fallos.append("/: falta el título del sitio")
    return {"ok": not fallos, "fallos": fallos}


def _aplicar(entorno: str, simular_fallo: bool) -> list[dict]:
    antes = {p["name"]: p["version"] for p in json.loads(wp(entorno, "plugin", "list", "--fields=name,version", "--format=json"))}
    wp(entorno, "plugin", "update", "--all", check=False)
    wp(entorno, "theme", "update", "--all", check=False)
    wp(entorno, "core", "update", "--minor", check=False)
    despues = {p["name"]: p["version"] for p in json.loads(wp(entorno, "plugin", "list", "--fields=name,version", "--format=json"))}
    if simular_fallo:   # después de leer las versiones: con el mu-plugin roto, WordPress (y wp-cli) ya no carga
        sh(entorno, f"mkdir -p /var/www/html/wp-content/mu-plugins && printf '{ROTO}' > /var/www/html/wp-content/mu-plugins/actualizacion-rota.php")
    return [{"plugin": n, "de": v, "a": despues.get(n, v)} for n, v in antes.items() if despues.get(n, v) != v]


def actualizar(simular_fallo: str | None = None) -> dict:
    reg = {"inicio": time.strftime("%Y-%m-%dT%H:%M:%S"), "simular_fallo": simular_fallo}
    copia = respaldar("prod", "antes-de-actualizar")
    reg["copia_previa"] = copia.name
    restaurar(copia, "staging")                                   # staging = copia exacta de producción
    reg["staging_cambios"] = _aplicar("staging", simular_fallo == "staging")
    reg["staging_humo"] = humo("staging")
    if not reg["staging_humo"]["ok"]:
        reg["resultado"] = "bloqueado_en_staging"
        reg["prod_intacto"] = humo("prod")["ok"]
        return reg
    copia2 = respaldar("prod", "antes-de-produccion")
    reg["copia_prod"] = copia2.name
    reg["prod_cambios"] = _aplicar("prod", simular_fallo == "prod")
    reg["prod_humo"] = humo("prod")
    if reg["prod_humo"]["ok"]:
        reg["resultado"] = "actualizado"
        return reg
    t0 = time.time()
    restaurar(copia2, "prod")                                     # vuelta atrás
    sh("prod", "rm -f /var/www/html/wp-content/mu-plugins/actualizacion-rota.php", check=False)
    reg["vuelta_atras_s"] = round(time.time() - t0, 1)
    reg["prod_humo_tras_vuelta_atras"] = humo("prod")
    reg["plugins_tras_vuelta_atras"] = {p["name"]: p["version"] for p in json.loads(wp("prod", "plugin", "list", "--fields=name,version", "--format=json"))}
    reg["resultado"] = "vuelta_atras" if reg["prod_humo_tras_vuelta_atras"]["ok"] else "vuelta_atras_fallida"
    return reg
