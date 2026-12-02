"""Levanta y rellena el sitio demo «Clínica Veterinaria Sosúa (demo)» en prod (8081) y deja staging (8082) instalado.
Instala a propósito una versión ANTIGUA de un plugin real (Classic Editor 1.6.3) para que haya una actualización que probar.
Uso: python -m cuidado.preparar"""
from __future__ import annotations

from .entorno import TITULO, URLS, compose, env, esperar, wp

PAGINAS = [
    ("Servicios", "<h2>Consultas y vacunas</h2><p>Consulta general, vacunas, desparasitación y cirugía menor para perros y gatos.</p><p>Horario: lunes a sábado de 8:00 a 18:00.</p>"),
    ("Citas", "<h2>Pida su cita</h2><p>Llame al consultorio o escríbanos. Las urgencias se atienden por orden de gravedad.</p>"),
    ("Contacto", "<h2>Dónde estamos</h2><p>Calle Principal, Sosúa, Puerto Plata (dirección ficticia de demostración).</p>"),
]


def instalar(entorno: str):
    e = env()
    url = URLS[entorno]
    wp(entorno, "core", "install", f"--url={url}", f"--title={TITULO}", "--admin_user=admin-demo", f"--admin_password={e['WP_ADMIN_PASS']}",
       "--admin_email=admin@example.test", "--skip-email")
    wp(entorno, "option", "update", "blogdescription", "Demo de plan de cuidado web · datos ficticios")
    wp(entorno, "rewrite", "structure", "/%postname%/")
    wp(entorno, "language", "core", "install", "es_ES", "--activate", check=False)


def _instalado(entorno: str) -> bool:
    from .entorno import compose as c
    return c("--profile", "cli", "run", "--rm", "-T", f"cli_{entorno}", "wp", "core", "is-installed", check=False).returncode == 0


def main():
    env()
    compose("up", "-d", "wp_prod", "wp_staging")
    for ent, url in URLS.items():
        assert esperar(url), f"{ent} no responde"
    for ent in URLS:
        if not _instalado(ent):
            instalar(ent)
    if not wp("prod", "post", "list", "--post_type=page", "--name=servicios", "--format=ids"):
        for titulo, html in PAGINAS:
            wp("prod", "post", "create", "--post_type=page", "--post_status=publish", f"--post_title={titulo}", f"--post_content={html}")
        wp("prod", "post", "create", "--post_type=post", "--post_status=publish", "--post_title=Vacunas de diciembre",
           "--post_content=<p>Recordatorio: campaña de vacuna antirrábica durante todo diciembre (contenido de demostración).</p>")
    if "classic-editor" not in wp("prod", "plugin", "list", "--field=name"):
        wp("prod", "plugin", "install", "classic-editor", "--version=1.6.3", "--activate")
    print("prod:", wp("prod", "plugin", "list", "--fields=name,status,version,update_version", "--format=csv"))
    print("listo:", URLS)


if __name__ == "__main__":
    main()
