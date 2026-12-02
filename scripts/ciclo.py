"""Un ciclo completo del plan sobre el demo y un sitio propio, con las tres pruebas de actualización:

1. Copia diaria de producción + prueba de restauración en staging.
2. Actualización con un fallo simulado en STAGING → producción no se toca.
3. Actualización con un fallo simulado en PRODUCCIÓN → vuelta atrás automática.
4. Actualización normal → staging, prueba y producción.
5. Revisiones pasivas (disponibilidad, TLS, seguridad, DMARC, axe) del demo y de studio.jeiperdservices.com (sitio propio de Jeremy).
6. Informes mensuales EN/ES (HTML y PDF) y panel multi-sitio.
Salida: verificacion/resultados.json, informes/, panel/index.html.  Uso: python scripts/ciclo.py (después de python -m cuidado.preparar)"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from cuidado import revisar  # noqa: E402
from cuidado.actualizar import actualizar  # noqa: E402
from cuidado.entorno import URLS, wp  # noqa: E402
from cuidado.informe import informe, panel, pdf  # noqa: E402
from cuidado.respaldo import probar_restauracion, respaldar  # noqa: E402

SIGUIENTES = {"demo": {"es": ["Añadir las cabeceras de seguridad que faltan en el servidor web.", "Bloquear readme.html, xmlrpc.php y el listado público de usuarios.", "Corregir los problemas de accesibilidad graves del tema."],
                       "en": ["Add the missing security headers on the web server.", "Block readme.html, xmlrpc.php and the public user list.", "Fix the theme's serious accessibility issues."]},
              "propio": {"es": ["Mantener la vigilancia mensual; sin acciones urgentes."], "en": ["Keep the monthly watch; no urgent actions."]}}


def revisar_sitio(nombre: str, url: str, dominio: str, es_wp: bool, rutas: list[str]) -> dict:
    return {"nombre": nombre, "url": url, "fecha": time.strftime("%Y-%m-%d"), "disponibilidad": revisar.disponibilidad(url),
            "tls": revisar.tls(dominio) if url.startswith("https://") else None, "seguridad": revisar.seguridad_pasiva(url, es_wp),
            "dmarc": revisar.dmarc(dominio), "accesibilidad": revisar.accesibilidad([url.rstrip("/") + r for r in rutas])}


def main():
    res = {"fecha": time.strftime("%Y-%m-%d")}
    copia = respaldar("prod", "diaria")
    res["restauracion"] = probar_restauracion(copia)
    print("restauración:", res["restauracion"]["exito"], res["restauracion"]["minutos"], "min")
    res["actualizacion_fallo_staging"] = actualizar(simular_fallo="staging")
    print("fallo en staging:", res["actualizacion_fallo_staging"]["resultado"])
    res["actualizacion_fallo_prod"] = actualizar(simular_fallo="prod")
    print("fallo en prod:", res["actualizacion_fallo_prod"]["resultado"], res["actualizacion_fallo_prod"].get("vuelta_atras_s"))
    res["actualizacion_normal"] = actualizar()
    print("normal:", res["actualizacion_normal"]["resultado"])
    res["plugins_finales"] = json.loads(wp("prod", "plugin", "list", "--fields=name,version", "--format=json"))

    demo = revisar_sitio("Clínica Veterinaria Sosúa (demo)", URLS["prod"], "clinicasosua-demo.test", True, ["/", "/servicios/", "/contacto/"])
    demo.update({"restauracion": res["restauracion"], "actualizaciones": [res["actualizacion_fallo_staging"], res["actualizacion_fallo_prod"], res["actualizacion_normal"]], "siguientes": SIGUIENTES["demo"]})
    propio = revisar_sitio("studio.jeiperdservices.com (sitio propio)", "https://studio.jeiperdservices.com/", "jeiperdservices.com", False, ["/"])
    propio["siguientes"] = SIGUIENTES["propio"]
    res["sitios"] = [demo, propio]
    for lang in ("es", "en"):
        pdf(informe(demo, lang), ROOT / "informes" / f"informe-demo-{lang}.pdf")
    (ROOT / "panel").mkdir(exist_ok=True)
    (ROOT / "panel" / "index.html").write_text(panel(res["sitios"]), encoding="utf-8")

    fs, fp, n = res["actualizacion_fallo_staging"], res["actualizacion_fallo_prod"], res["actualizacion_normal"]
    viejos = {c["plugin"]: c["de"] for c in fp.get("prod_cambios", [])}
    res["criterios"] = {
        "restauracion_probada": res["restauracion"]["exito"],
        "fallo_en_staging_no_toca_produccion": fs["resultado"] == "bloqueado_en_staging" and fs["prod_intacto"],
        "actualizacion_con_vuelta_atras_probada": fp["resultado"] == "vuelta_atras" and all(fp["plugins_tras_vuelta_atras"].get(k) == v for k, v in viejos.items()) and bool(viejos),
        "actualizacion_normal_aplicada": n["resultado"] == "actualizado" and bool(n.get("prod_cambios")),
        "informes_generados": all((ROOT / "informes" / f"informe-demo-{l}.pdf").exists() for l in ("es", "en")),
        "panel_generado": (ROOT / "panel" / "index.html").exists(),
    }
    (ROOT / "verificacion").mkdir(exist_ok=True)
    (ROOT / "verificacion" / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps(res["criterios"], indent=1))


if __name__ == "__main__":
    main()
