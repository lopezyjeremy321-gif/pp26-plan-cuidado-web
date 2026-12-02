# DECISIONES · PP26

| Fecha | Decisión | Por qué |
|---|---|---|
| 2026-12-02 | PP26 sustituye al micro-SaaS de scripts de pago (N9 original). | La lista auditada lo reemplaza: tras la FAQ 1588 de PCI SSC, un SaaS para tiendas pequeñas tiene alto riesgo de facturar US$0. El monitoreo de scripts queda como módulo del plan. |
| 2026-12-02 | WordPress real en Docker con imágenes oficiales (wordpress 6.8 php8.3, wordpress:cli, mariadb 11.4), producción y staging separados. | El prompt pide un WordPress demo; probar copia, restauración y vuelta atrás en algo real vale más que simularlo. Descarga con el permiso de descargas abiertas. |
| 2026-12-02 | La copia incluye **todo** el WordPress (núcleo, plugins, temas, subidas) además de la base, con SHA-256. | Copiar solo `wp-content` no revertiría una actualización del núcleo. Una copia alterada no se restaura (test). |
| 2026-12-02 | La actualización rota se simula con un mu-plugin que llama a una función inexistente. | Reproduce lo que pasa cuando un plugin da error fatal al actualizar, sin depender de que exista una versión rota real. |
| 2026-12-02 | Versión antigua real de un plugin real (Classic Editor 1.6.3) para que haya una actualización que aplicar. | Así la actualización normal y la vuelta atrás se comprueban con versiones reales de wordpress.org. |
| 2026-12-02 | Segundo sitio del panel: studio.jeiperdservices.com, solo revisiones pasivas. | Es sitio propio de Jeremy (ya autorizado en proyectos anteriores) y da datos reales de TLS y DMARC; el demo usa un dominio `.test`. |
| 2026-12-02 | Contraseñas de la base y del administrador aleatorias en `.env` (fuera de git); el test comprueba que no hay contraseñas escritas en el código. | Regla de no dejar secretos en repos. |
