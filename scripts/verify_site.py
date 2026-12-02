"""Verificación del sitio de PP26: axe (WCAG 2.2 AA + buenas prácticas) en EN y ES, claro y oscuro; móvil sin scroll horizontal;
archivos servidos. Añade el resultado a verificacion/sitio.json (los criterios del ciclo están en resultados.json)."""
import functools
import json
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]


class Q(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    s = ThreadingHTTPServer(("127.0.0.1", 4520), functools.partial(Q, directory=str(ROOT / "site")))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base, out, axe = "http://127.0.0.1:4520", {"axe": {}}, Axe()
    with sync_playwright() as p:
        b = p.chromium.launch()
        for scheme in ("light", "dark"):
            pg = b.new_page(color_scheme=scheme, viewport={"width": 1280, "height": 900})
            for path in ("/", "/es/"):
                pg.goto(base + path)
                v = axe.run(pg, options={"runOnly": {"type": "tag", "values": TAGS}}).response["violations"]
                out["axe"][f"{path} {scheme}"] = [{"id": x["id"], "n": len(x["nodes"])} for x in v]
            if scheme == "light":
                pg.goto(base + "/es/")
                pg.screenshot(path=str(ROOT / "docs" / "capturas" / "pagina-claro.png"), full_page=True)
            pg.close()
        pg = b.new_page(viewport={"width": 390, "height": 844})
        for path in ("/", "/es/"):
            pg.goto(base + path)
            out[f"movil_sin_scroll_horizontal {path}"] = pg.evaluate("document.documentElement.scrollWidth <= innerWidth")
        out["archivos"] = {f: pg.request.get(base + f).status == 200 for f in ("/informe-demo-es.pdf", "/informe-demo-en.pdf", "/panel.html", "/panel.png", "/demo.mp4", "/demo-es.vtt")}
        b.close()
    s.shutdown()
    out["axe_total"] = sum(x["n"] for v in out["axe"].values() for x in v)
    (ROOT / "verificacion" / "sitio.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
