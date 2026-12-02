# PP26 · Plan de cuidado web automatizado y probado

Prueba técnica del negocio **N9** (plan de cuidado web). Un WordPress de demostración, «Clínica Veterinaria Sosúa (demo)», corre en Docker como **producción y staging**. Un script ejecuta el ciclo mensual completo y lo comprueba de verdad: copia y restauración, tres escenarios de actualización, revisiones pasivas, informe mensual EN/ES y panel multi-sitio.

Caso de estudio: https://pp26-plan-cuidado-web.vercel.app/es/ · English: https://pp26-plan-cuidado-web.vercel.app/ · Negocio: https://n09-plan-cuidado-web.vercel.app/es/plan-de-cuidado/

![Informe mensual](docs/capturas/informe.png)
![Panel multi-sitio](docs/capturas/panel.png)

## Resultados de la última ejecución (`verificacion/resultados.json`, 2026-12-02)
| Comprobación | Resultado |
|---|---|
| Copia de producción restaurada en staging y comprobada (título, páginas, entradas, SHA-256) | sí, 1,17 min |
| Actualización que rompe **staging** → producción intacta | sí |
| Actualización que rompe **producción** → vuelta atrás automática, vuelven Akismet 5.5 y Classic Editor 1.6.3 | sí, 63 s |
| Actualización normal (staging → prueba → producción): Akismet 5.5 → 5.7.2, Classic Editor 1.6.3 → 1.7.0 | sí |
| Informe mensual (ES y EN, PDF) y panel multi-sitio | generados |
| Revisión pasiva del demo | axe: 3 nodos graves; faltan 5 cabeceras; expuestos `/readme.html` y `/xmlrpc.php`; la API lista usuarios; WordPress 6.8.13 (última 7.1.5) |
| Revisión pasiva del sitio propio studio.jeiperdservices.com | HTTP 200, TLS de jeiperdservices.com 66 días, DMARC `quarantine` |
| Accesibilidad del sitio del caso (axe, ES y EN, claro y oscuro) | 0 violaciones; móvil sin scroll horizontal |
| Pruebas sin Docker | 5/5 OK |

## Cómo correrlo
```
pip install -r requirements.txt
python -m cuidado.preparar      # levanta prod (8081) y staging (8082) con Docker y rellena el demo
python scripts/ciclo.py         # ciclo completo (~20 min por las copias)
python scripts/capturas.py      # capturas y video de 75 s
python scripts/build_site.py && python scripts/verify_site.py
python -m unittest discover -s tests -t .
```

## Límites
- Copias en una carpeta del anfitrión fuera de los contenedores; con clientes reales, almacenamiento externo cifrado.
- La actualización rota se simula con un mu-plugin que llama a una función inexistente.
- La comprobación TLS del sitio propio miró el dominio principal (jeiperdservices.com), no el subdominio.
- Solo revisiones pasivas en sitios con autorización.

Autor: Jeremy López · Jeiperd Solutions · Licencia MIT
