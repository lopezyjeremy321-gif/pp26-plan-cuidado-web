"""Pruebas sin Docker de PP26: informe y panel a partir de los resultados reales, DMARC de dominios de prueba, integridad de copias,
y que no queden datos privados ni contraseñas en el repo. Las pruebas con WordPress real están en scripts/ciclo.py."""
import json
import re
import tempfile
import unittest
from pathlib import Path

from cuidado import revisar
from cuidado.informe import informe, panel
from cuidado.respaldo import verificar_integridad

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "verificacion" / "resultados.json"


class Informe(unittest.TestCase):
    def setUp(self):
        if not RES.exists():
            self.skipTest("falta verificacion/resultados.json (correr scripts/ciclo.py)")
        self.r = json.loads(RES.read_text(encoding="utf-8"))

    def test_informe_es_y_en(self):
        demo = self.r["sitios"][0]
        es, en = informe(demo, "es"), informe(demo, "en")
        self.assertIn("Copias de seguridad", es)
        self.assertIn("Backups", en)
        self.assertIn(str(self.r["restauracion"]["minutos"]), es)
        self.assertIn("No es una auditoría de intrusión", es)
        for h in (es, en):
            self.assertNotRegex(h, r"\{[a-z]\}|None")

    def test_panel_todos_los_sitios(self):
        h = panel(self.r["sitios"])
        for s in self.r["sitios"]:
            self.assertIn(s["nombre"].split(" (")[0], h)


class Revisiones(unittest.TestCase):
    def test_dmarc_dominio_de_prueba(self):
        self.assertEqual(revisar.dmarc("clinica-demo.test")["nota"], "dominio de prueba: no aplica")


class Integridad(unittest.TestCase):
    def test_copia_alterada_no_pasa(self):
        d = Path(tempfile.mkdtemp())
        (d / "db.sql").write_text("SELECT 1;", encoding="utf-8")
        (d / "sitio.tgz").write_bytes(b"datos")
        import hashlib
        man = {"archivos": {f: {"sha256": hashlib.sha256((d / f).read_bytes()).hexdigest()} for f in ("db.sql", "sitio.tgz")}}
        (d / "manifiesto.json").write_text(json.dumps(man), encoding="utf-8")
        self.assertTrue(verificar_integridad(d))
        (d / "db.sql").write_text("DROP TABLE wp_posts;", encoding="utf-8")
        self.assertFalse(verificar_integridad(d))


class Repo(unittest.TestCase):
    def test_sin_secretos_ni_correos_privados(self):
        self.assertIn(".env", (ROOT / ".gitignore").read_text(encoding="utf-8"))
        for p in list((ROOT / "cuidado").glob("*.py")) + list((ROOT / "scripts").glob("*.py")) + [ROOT / "docker-compose.yml"]:
            t = p.read_text(encoding="utf-8")
            self.assertNotIn("luisfeliz073", t.lower())
            self.assertIsNone(re.search(r"PASSWORD:\s*[\"']?[A-Za-z0-9]{8,}", t), p.name)   # contraseñas solo por variables


if __name__ == "__main__":
    unittest.main()
