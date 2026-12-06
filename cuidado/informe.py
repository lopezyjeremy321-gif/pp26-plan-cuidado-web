"""Informe mensual en lenguaje llano (EN/ES), HTML → PDF, y panel multi-sitio estático a partir de verificacion/resultados.json."""
from __future__ import annotations

import html
from pathlib import Path

E = html.escape
AVISO = {"es": "Este informe documenta revisiones pasivas en una fecha concreta. No es una auditoría de intrusión ni una certificación.",
         "en": "This report documents passive checks at a point in time. It is not a penetration test or a certification."}
T = {"es": {"t": "Informe mensual del plan de cuidado", "res": "En pocas palabras", "cop": "Copias de seguridad", "act": "Actualizaciones", "mon": "Disponibilidad y conexión segura",
            "acc": "Accesibilidad (axe, WCAG 2.2 AA)", "seg": "Seguridad pasiva", "corr": "Correo (DMARC)", "sig": "Qué haremos el mes que viene", "ok": "bien", "rev": "revisar",
            "rest": "Restauración probada en staging: {m} min, mismo título, páginas y entradas, integridad SHA-256 correcta.", "rest_mal": "La restauración de prueba FALLÓ: se revisa hoy.",
            "upd": {"actualizado": "Se actualizó en staging, se probó y se pasó a producción.", "vuelta_atras": "La actualización rompió producción y se volvió atrás automáticamente en {s} s; el sitio funciona.",
                    "bloqueado_en_staging": "La actualización falló en staging y producción no se tocó."},
            "faltan": "Faltan cabeceras: {x}.", "expuestos": "Archivos visibles que conviene ocultar: {x}.", "usuarios": "La API pública lista los nombres de usuario.", "version": "WordPress {a} (última: {b}).",
            "nodos": "{n} elementos con problemas automáticos ({c} críticos, {s} graves).", "dmarc_na": "Dominio de prueba: no aplica.", "dmarc": "Política: {p}."},
     "en": {"t": "Monthly care plan report", "res": "In short", "cop": "Backups", "act": "Updates", "mon": "Uptime and TLS",
            "acc": "Accessibility (axe, WCAG 2.2 AA)", "seg": "Passive security", "corr": "Email (DMARC)", "sig": "What we'll do next month", "ok": "good", "rev": "review",
            "rest": "Restore tested in staging: {m} min, same title, pages and posts, SHA-256 integrity OK.", "rest_mal": "The test restore FAILED: being fixed today.",
            "upd": {"actualizado": "Updated in staging, tested, then applied to production.", "vuelta_atras": "The update broke production and was rolled back automatically in {s} s; the site works.",
                    "bloqueado_en_staging": "The update failed in staging, so production was not touched."},
            "faltan": "Missing headers: {x}.", "expuestos": "Visible files worth hiding: {x}.", "usuarios": "The public API lists usernames.", "version": "WordPress {a} (latest: {b}).",
            "nodos": "{n} elements with automated issues ({c} critical, {s} serious).", "dmarc_na": "Test domain: not applicable.", "dmarc": "Policy: {p}."}}
CSS = ("@page{size:A4;margin:15mm}body{font:10.5pt/1.5 'Segoe UI',Arial,sans-serif;color:#1c2321}h1{font-size:19pt;margin:0 0 4px}h2{font-size:12.5pt;margin:14px 0 4px;color:#1f5c4a}"
       ".k{display:flex;gap:10px;flex-wrap:wrap}.k div{border:1px solid #cfd8d4;border-top:4px solid #1f5c4a;border-radius:6px;padding:6px 10px;min-width:110px}.k b{display:block;font-size:14pt}"
       ".ok{color:#1d6b3f;font-weight:700}.rev{color:#9a4a00;font-weight:700}.pie{margin-top:16px;color:#4d5653;font-size:8.5pt;border-top:1px solid #cfd8d4;padding-top:6px}")


def informe(sitio: dict, lang: str) -> str:
    t = T[lang]
    r = sitio
    estado = lambda ok: f'<span class="{"ok" if ok else "rev"}">{t["ok"] if ok else t["rev"]}</span>'
    acc, seg, dm = r["accesibilidad"], r["seguridad"], r["dmarc"]
    kpis = [(f'{r["disponibilidad"]["ms"]} ms', t["mon"]), (str(acc["total_nodos"]), t["acc"]), (str(len(seg["cabeceras_que_faltan"]) + len(seg["archivos_expuestos"])), t["seg"])]
    if r.get("restauracion"):
        kpis.insert(0, (f'{r["restauracion"]["minutos"]} min', t["cop"]))
    partes = [f'<div class="k">{"".join(f"<div><b>{E(a)}</b>{E(b)}</div>" for a, b in kpis)}</div>']
    if r.get("restauracion"):
        rs = r["restauracion"]
        partes.append(f'<h2>{t["cop"]} · {estado(rs["exito"])}</h2><p>{E(t["rest"].format(m=str(rs["minutos"]).replace(".", ",") if lang == "es" else rs["minutos"]) if rs["exito"] else t["rest_mal"])}</p>')
    if r.get("actualizaciones"):
        dec = (lambda x: str(x).replace(".", ",")) if lang == "es" else str
        donde = {"es": " (en staging) ", "en": " (in staging) "}
        filas = "".join(f'<li>{E(t["upd"][u["resultado"]].format(s=dec(u.get("vuelta_atras_s", ""))))}' + (donde[lang] if u["resultado"] == "bloqueado_en_staging" else " ")
                        + ", ".join(f'{c["plugin"]} {c["de"]} → {c["a"]}' for c in u.get("prod_cambios") or u.get("staging_cambios") or []) + "</li>" for u in r["actualizaciones"])
        partes.append(f'<h2>{t["act"]}</h2><ul>{filas}</ul>')
    d = r["disponibilidad"]
    tl = r.get("tls")
    partes.append(f'<h2>{t["mon"]} · {estado(d["ok"] and (tl is None or tl["ok"]))}</h2><p>HTTP {d["estado"]} · {d["ms"]} ms' + (f' · TLS: {tl.get("dias_restantes", "?")} días' if tl else "") + "</p>")
    c = acc["nodos_por_impacto"]
    top = sorted({x["ayuda"]: x for v in acc["paginas"].values() for x in v}.values(), key=lambda x: -x["nodos"])[:4]
    lista_top = "".join("<li>" + E(x["ayuda"]) + " (" + str(x["nodos"]) + ")</li>" for x in top)
    partes.append(f'<h2>{t["acc"]} · {estado(c["critical"] + c["serious"] == 0)}</h2><p>{E(t["nodos"].format(n=acc["total_nodos"], c=c["critical"], s=c["serious"]))}</p><ul>{lista_top}</ul>')
    seg_txt = []
    if seg["cabeceras_que_faltan"]:
        seg_txt.append(t["faltan"].format(x=", ".join(seg["cabeceras_que_faltan"])))
    if seg["archivos_expuestos"]:
        seg_txt.append(t["expuestos"].format(x=", ".join(seg["archivos_expuestos"])))
    if seg.get("lista_de_usuarios_publica"):
        seg_txt.append(t["usuarios"])
    if seg.get("version_anunciada"):
        seg_txt.append(t["version"].format(a=seg["version_anunciada"], b=seg.get("ultima_version") or "?"))
    partes.append(f'<h2>{t["seg"]} · {estado(not seg["cabeceras_que_faltan"] and not seg["archivos_expuestos"])}</h2><ul>{"".join(f"<li>{E(x)}</li>" for x in seg_txt)}</ul>')
    partes.append(f'<h2>{t["corr"]}</h2><p>{E(t["dmarc_na"] if dm.get("politica") is None and dm.get("nota") else t["dmarc"].format(p=dm.get("politica") or "—"))}</p>')
    partes.append(f'<h2>{t["sig"]}</h2><ol>{"".join(f"<li>{E(x)}</li>" for x in r["siguientes"][lang])}</ol>')
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{E(t["t"])} · {E(r["nombre"])}</title><style>{CSS}</style></head><body>'
            f'<h1>{E(t["t"])}</h1><p>{E(r["nombre"])} · {E(r["url"])} · {E(r["fecha"])}</p>{"".join(partes)}<p class="pie">{AVISO[lang]}</p></body></html>')


def panel(sitios: list[dict]) -> str:
    def fila(r):
        acc, seg = r["accesibilidad"], r["seguridad"]
        celdas = [r["nombre"], f'HTTP {r["disponibilidad"]["estado"]} · {r["disponibilidad"]["ms"]} ms', (f'{r["tls"].get("dias_restantes", "—")} días' if r.get("tls") else "—"),
                  (("✓ " + str(r["restauracion"]["minutos"]) + " min") if r.get("restauracion", {}).get("exito") else ("✗" if r.get("restauracion") else "—")),
                  ", ".join(u["resultado"] for u in r.get("actualizaciones", [])) or "—", f'{acc["nodos_por_impacto"]["critical"]} / {acc["nodos_por_impacto"]["serious"]} / {acc["total_nodos"]}',
                  f'{len(seg["cabeceras_que_faltan"])} cab. · {len(seg["archivos_expuestos"])} arch.', r["dmarc"].get("politica") or "n/a"]
        return "<tr>" + "".join(f"<td>{E(str(c))}</td>" for c in celdas) + "</tr>"
    cab = ["Sitio", "Disponibilidad", "TLS", "Restauración", "Actualizaciones", "axe crít./graves/total", "Seguridad pasiva", "DMARC"]
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Panel multi-sitio · plan de cuidado</title>'
            f'<style>body{{font:15px/1.5 system-ui,sans-serif;margin:24px;color:#1c2321;background:#f4f6f5}}table{{border-collapse:collapse;width:100%;background:#fff}}td,th{{border:1px solid #cfd8d4;padding:6px 9px;text-align:left}}th{{background:#e6ece9}}.tabla{{overflow-x:auto;max-width:100%}}.tabla:focus-visible{{outline:2px solid #1c2321;outline-offset:2px}}@media (max-width:600px){{body{{margin:12px}}}}</style></head>'
            f'<body><main><h1>Panel multi-sitio</h1><div class="tabla" tabindex="0" role="region" aria-label="Panel multi-sitio"><table><thead><tr>{"".join(f"<th>{c}</th>" for c in cab)}</tr></thead><tbody>{"".join(fila(r) for r in sitios)}</tbody></table></div></main></body></html>')


def pdf(html_text: str, destino: Path):
    from playwright.sync_api import sync_playwright
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_suffix(".html")
    tmp.write_text(html_text, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(tmp.resolve().as_uri())
        pg.pdf(path=str(destino), format="A4", print_background=True)
        b.close()
