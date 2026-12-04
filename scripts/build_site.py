"""Genera site/: caso de estudio EN (/) y ES (/es/) con los resultados REALES del último ciclo (verificacion/resultados.json):
restauración probada, actualización con fallo en staging, con fallo en producción (vuelta atrás) y normal; revisiones pasivas;
informes PDF EN/ES, panel multi-sitio y video. Uso: python scripts/ciclo.py && python scripts/build_site.py"""
from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
URL = "https://pp26-plan-cuidado-web.vercel.app"
REPO = "https://github.com/lopezyjeremy321-gif/pp26-plan-cuidado-web"
N9 = "https://n09-plan-cuidado-web.vercel.app"
E = html.escape

T = {
    "en": {"path": "/", "other": "/es/", "ol": "Español", "title": "Website care plan, automated and tested · case study",
           "skip": "Skip to content", "tag": "Website care plan", "cta": "See the care plan service", "h1": "WordPress care plan automation, tested: backups that restore and updates that roll back",
           "hero": "A demo WordPress site, “Clínica Veterinaria Sosúa (demo)”, runs in Docker as production and staging. One script runs the whole monthly cycle: backup and restore test, three update scenarios (one that breaks staging, one that breaks production, one normal), passive checks, a monthly report and a multi-site dashboard. Everything below comes from the last run.",
           "res_h": "Results of the last run", "cols": ["Check", "Result"],
           "filas": {"restauracion_probada": "Backup restored in staging and checked (title, pages, posts, SHA-256)", "fallo_en_staging_no_toca_produccion": "Update breaks staging → production untouched",
                     "actualizacion_con_vuelta_atras_probada": "Update breaks production → automatic rollback, old plugin versions back", "actualizacion_normal_aplicada": "Normal update: staging → test → production",
                     "informes_generados": "Monthly report generated (EN and ES, PDF)", "panel_generado": "Multi-site dashboard generated"},
           "si": "yes", "no": "no", "det_h": "Details", "rest": "Restore: {m} min.", "va": "Rollback: {s} s.", "upd": "Updated: {c}.",
           "pas_h": "Passive checks", "pas": "Demo site: {n} accessibility issues found by axe ({g} critical or serious); {c} missing security headers; exposed: {a}. Own site studio.jeiperdservices.com: HTTP {h}, TLS {d} days, DMARC {p}.",
           "dl_h": "Files", "dl": [("Monthly report (PDF, English)", "/informe-demo-en.pdf"), ("Informe mensual (PDF, español)", "/informe-demo-es.pdf"), ("Multi-site dashboard", "/panel.html"), ("Video (75 s)", "/demo.mp4")],
           "n9": "The business built on this: website care plan (N9)", "lim_h": "Limits", "lim": ["Local demo: backups go to a host folder outside the containers; for clients, encrypted off-site storage.", "The broken update is simulated with a must-use plugin that calls a missing function, like a plugin that fatals after updating.", "Passive checks only, on sites with authorization; no intrusion tests."],
           "foot": "Jeremy López · Jeiperd Solutions · MIT License"},
    "es": {"path": "/es/", "other": "/", "ol": "English", "title": "Plan de cuidado web automatizado y probado · caso de estudio",
           "skip": "Saltar al contenido", "tag": "Plan de cuidado web", "cta": "Ver el plan de cuidado web", "h1": "Mantenimiento de WordPress automatizado y probado: copias que se restauran y actualizaciones que vuelven atrás",
           "hero": "Un WordPress de demostración, «Clínica Veterinaria Sosúa (demo)», corre en Docker como producción y staging. Un solo script ejecuta el ciclo mensual completo: copia y prueba de restauración, tres escenarios de actualización (uno que rompe staging, uno que rompe producción y uno normal), revisiones pasivas, informe mensual y panel multi-sitio. Todo lo de abajo sale de la última ejecución.",
           "res_h": "Resultados de la última ejecución", "cols": ["Comprobación", "Resultado"],
           "filas": {"restauracion_probada": "Copia restaurada en staging y comprobada (título, páginas, entradas, SHA-256)", "fallo_en_staging_no_toca_produccion": "Actualización que rompe staging → producción intacta",
                     "actualizacion_con_vuelta_atras_probada": "Actualización que rompe producción → vuelta atrás automática, vuelven las versiones viejas", "actualizacion_normal_aplicada": "Actualización normal: staging → prueba → producción",
                     "informes_generados": "Informe mensual generado (ES y EN, PDF)", "panel_generado": "Panel multi-sitio generado"},
           "si": "sí", "no": "no", "det_h": "Detalles", "rest": "Restauración: {m} min.", "va": "Vuelta atrás: {s} s.", "upd": "Actualizado: {c}.",
           "pas_h": "Revisiones pasivas", "pas": "Sitio demo: {n} problemas de accesibilidad encontrados por axe ({g} críticos o graves); faltan {c} cabeceras de seguridad; expuestos: {a}. Sitio propio studio.jeiperdservices.com: HTTP {h}, TLS {d} días, DMARC {p}.",
           "dl_h": "Archivos", "dl": [("Informe mensual (PDF, español)", "/informe-demo-es.pdf"), ("Monthly report (PDF, English)", "/informe-demo-en.pdf"), ("Panel multi-sitio", "/panel.html"), ("Video (75 s)", "/demo.mp4")],
           "n9": "El negocio que se apoya en esto: plan de cuidado web (N9)", "lim_h": "Límites", "lim": ["Demo local: las copias van a una carpeta del anfitrión fuera de los contenedores; con clientes, almacenamiento externo cifrado.", "La actualización rota se simula con un mu-plugin que llama a una función inexistente, como un plugin que da error fatal al actualizar.", "Solo revisiones pasivas, en sitios con autorización; sin pruebas de intrusión."],
           "foot": "Jeremy López · Jeiperd Solutions · Licencia MIT"},
}


def page(lang: str, r: dict) -> str:
    t, es = T[lang], lang == "es"
    dec = (lambda x: str(x).replace(".", ",")) if es else str
    filas = "".join(f'<tr><th scope="row">{E(t["filas"][k])}</th><td class="{"ok" if v else "mal"}">{t["si"] if v else t["no"]}</td></tr>' for k, v in r["criterios"].items())
    fp, un = r["actualizacion_fallo_prod"], r["actualizacion_normal"]
    det = [t["rest"].format(m=dec(r["restauracion"]["minutos"])), t["va"].format(s=dec(fp.get("vuelta_atras_s"))),
           t["upd"].format(c=", ".join(f'{c["plugin"]} {c["de"]} → {c["a"]}' for c in un.get("prod_cambios", [])))]
    demo, propio = r["sitios"]
    acc, seg = demo["accesibilidad"], demo["seguridad"]
    pas = t["pas"].format(n=acc["total_nodos"], g=acc["nodos_por_impacto"]["critical"] + acc["nodos_por_impacto"]["serious"], c=len(seg["cabeceras_que_faltan"]),
                          a=", ".join(seg["archivos_expuestos"]) or "—", h=propio["disponibilidad"]["estado"], d=(propio.get("tls") or {}).get("dias_restantes", "—"), p=propio["dmarc"].get("politica") or "—")
    dl = "".join(f'<li><a href="{u}">{E(n)}</a></li>' for n, u in t["dl"])
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(t["title"])}</title>
<meta name="description" content="{E(t["hero"][:150])}"><link rel="canonical" href="{URL}{t["path"]}"><link rel="alternate" hreflang="en" href="{URL}/"><link rel="alternate" hreflang="es" href="{URL}/es/">
<meta property="og:image" content="{URL}/panel.png"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/site.css"></head>
<body><a class="skip" href="#main">{t["skip"]}</a><header class="hallmark"><div class="bar"><span class="tag">{t["tag"]}</span><a href="{t["other"]}" hreflang="{"es" if lang == "en" else "en"}" lang="{"es" if lang == "en" else "en"}">{t["ol"]}</a></div>
<div class="hero"><h1>{E(t["h1"])}</h1><p>{E(t["hero"])}</p><p><a class="cta" href="{N9}{"/es/plan-de-cuidado/" if es else "/care-plan/"}">{t["cta"]}</a></p></div></header>
<main id="main" class="wrap">
<section aria-labelledby="h-r"><h2 id="h-r">{t["res_h"]}</h2><div class="tabla"><table><thead><tr>{"".join(f'<th scope="col">{c}</th>' for c in t["cols"])}</tr></thead><tbody>{filas}</tbody></table></div>
<h3>{t["det_h"]}</h3><ul>{"".join(f"<li>{E(x)}</li>" for x in det)}</ul></section>
<section aria-labelledby="h-p"><h2 id="h-p">{t["pas_h"]}</h2><p class="lead">{E(pas)}</p><figure><img src="/panel.png" alt="" width="1280" height="420" loading="lazy"></figure></section>
<section aria-labelledby="h-d"><h2 id="h-d">{t["dl_h"]}</h2><ul class="descargas">{dl}</ul><video controls preload="none" width="1280" height="720" poster="/panel.png"><source src="/demo.mp4" type="video/mp4"><track kind="captions" src="/demo-{lang}.vtt" srclang="{lang}" label="{"Español" if es else "English"}" default></video>
<p><a href="{N9}{"/es/plan-de-cuidado/" if es else "/care-plan/"}">{t["n9"]}</a></p></section>
<section aria-labelledby="h-l"><h2 id="h-l">{t["lim_h"]}</h2><ul>{"".join(f"<li>{E(x)}</li>" for x in t["lim"])}</ul></section>
</main><footer class="wrap"><p>{t["foot"]} · <a href="{REPO}">GitHub</a></p></footer></body></html>"""



def _panel_sin_inline(origen, destino, css, href):
    """Copia el panel moviendo su <style> a un .css: la CSP del sitio (style-src 'self') bloquea estilos en línea."""
    import re as _re
    html = origen.read_text(encoding="utf-8")
    bloques = _re.findall(r"<style[^>]*>(.*?)</style>", html, _re.S)
    css.write_text("\n".join(bloques), encoding="utf-8")
    html = _re.sub(r"<style[^>]*>.*?</style>", "", html, flags=_re.S).replace("</head>", f'<link rel="stylesheet" href="{href}"></head>', 1)
    destino.write_text(html, encoding="utf-8")

def main():
    r = json.loads((ROOT / "verificacion" / "resultados.json").read_text(encoding="utf-8"))
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "es").mkdir(parents=True)
    for f in ("site.css", "favicon.svg", "vercel.json", "demo.mp4", "demo-en.vtt", "demo-es.vtt"):
        if (ROOT / "web" / f).exists():
            shutil.copy(ROOT / "web" / f, SITE / f)
    if (ROOT / "web" / "fonts").exists():  # las fuentes que pide site.css (antes daban 404)
        shutil.copytree(ROOT / "web" / "fonts", SITE / "fonts")
    for l in ("es", "en"):
        shutil.copy(ROOT / "informes" / f"informe-demo-{l}.pdf", SITE / f"informe-demo-{l}.pdf")
    _panel_sin_inline(ROOT / "panel" / "index.html", SITE / "panel.html", SITE / "panel.css", "/panel.css")
    if (ROOT / "docs" / "capturas" / "panel.png").exists():
        shutil.copy(ROOT / "docs" / "capturas" / "panel.png", SITE / "panel.png")
    (SITE / "index.html").write_text(page("en", r), encoding="utf-8")
    (SITE / "es" / "index.html").write_text(page("es", r), encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      f"<url><loc>{URL}/</loc></url><url><loc>{URL}/es/</loc></url></urlset>\n", encoding="utf-8")
    print("site/ listo:", sum(1 for _ in SITE.rglob("*") if _.is_file()), "archivos")


if __name__ == "__main__":
    main()
    import seo  # SEO: og/twitter/JSON-LD que falten (scripts/seo.py)
    print("SEO completado en", seo.completar(ROOT), "páginas")
