# AGENTS.md · PP26 Plan de cuidado web (prueba técnica de N9)

| Qué | Dónde / comando |
|---|---|
| Sitio demo en Docker (prod 8081, staging 8082) | `docker-compose.yml`; `python -m cuidado.preparar` (crea `.env` con contraseñas aleatorias, instala WordPress, páginas y Classic Editor 1.6.3 para tener una actualización pendiente) |
| Copias y restauración | `cuidado/respaldo.py` (todo el WordPress + base, SHA-256, restauración en staging) |
| Actualizaciones con staging y vuelta atrás | `cuidado/actualizar.py` (`simular_fallo="staging"` o `"prod"` para probarlo) |
| Revisiones pasivas | `cuidado/revisar.py` (disponibilidad, TLS, cabeceras, archivos expuestos, usuarios públicos, versión, DMARC, axe) |
| Informe mensual EN/ES y panel multi-sitio | `cuidado/informe.py` |
| Ciclo completo | `python scripts/ciclo.py` → `verificacion/resultados.json`, `informes/`, `panel/` |
| Capturas y video | `python scripts/capturas.py` |
| Sitio del caso | `python scripts/build_site.py` → `site/` (Vercel `pp26-plan-cuidado-web`) |
| Pruebas sin Docker | `python -m unittest discover -s tests -t .` |

## Reglas
- `.env`, `sitios/` y `respaldos/` nunca van a git.
- Solo revisiones pasivas, en sitios con autorización (el demo y el sitio propio de Jeremy). Nada de pruebas de intrusión.
- No apagar contenedores ajenos a `pp26` (en esta máquina hay otros proyectos en Docker).
