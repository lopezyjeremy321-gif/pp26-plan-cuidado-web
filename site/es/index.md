---
title: "Mantenimiento de WordPress automatizado | Jeiperd"
description: "Caso: un WordPress demo en Docker ejecuta cada mes copia con prueba de restauración, actualizaciones con vuelta atrás e informe PDF. Mira el plan."
url: "https://pp26-plan-cuidado-web.vercel.app/es/"
lang: "es"
updated: "2026-12-04"
---

## Resultados de la última ejecución

| Comprobación | Resultado |
| Copia restaurada en staging y comprobada (título, páginas, entradas, SHA-256) | sí |
| Actualización que rompe staging → producción intacta | sí |
| Actualización que rompe producción → vuelta atrás automática, vuelven las versiones viejas | sí |
| Actualización normal: staging → prueba → producción | sí |
| Informe mensual generado (ES y EN, PDF) | sí |
| Panel multi-sitio generado | sí |

### Detalles

- Restauración: 1,17 min.
- Vuelta atrás: 63,0 s.
- Actualizado: akismet 5.5 → 5.7.2, classic-editor 1.6.3 → 1.7.0.

## Revisiones pasivas

Sitio demo: 3 problemas de accesibilidad encontrados por axe (3 críticos o graves); faltan 5 cabeceras de seguridad; expuestos: /readme.html, /xmlrpc.php. Sitio propio studio.jeiperdservices.com: HTTP 200, TLS 66 días, DMARC quarantine.

## Archivos

- [Informe mensual (PDF, español)](https://pp26-plan-cuidado-web.vercel.app/informe-demo-es.pdf)
- [Monthly report (PDF, English)](https://pp26-plan-cuidado-web.vercel.app/informe-demo-en.pdf)
- [Panel multi-sitio](https://pp26-plan-cuidado-web.vercel.app/panel.html)
- [Video (75 s)](https://pp26-plan-cuidado-web.vercel.app/demo.mp4)

[El negocio que se apoya en esto: plan de cuidado web (N9)](https://n09-plan-cuidado-web.vercel.app/es/plan-de-cuidado/)

## Límites

- Demo local: las copias van a una carpeta del anfitrión fuera de los contenedores; con clientes, almacenamiento externo cifrado.
- La actualización rota se simula con un mu-plugin que llama a una función inexistente, como un plugin que da error fatal al actualizar.
- Solo revisiones pasivas, en sitios con autorización; sin pruebas de intrusión.

## Preguntas frecuentes

### ¿La automatización del plan de cuidado de WordPress es de código abierto?

Sí, el código está en GitHub con licencia MIT.

### ¿Cómo se comprueba que una copia de WordPress de verdad se restaura?

La copia se restaura en staging y se comprueban título, páginas, entradas y SHA-256. En la última ejecución, la restauración tardó 1,17 minutos.

### ¿Qué pasa si la actualización de un plugin rompe mi WordPress?

Si rompe staging, producción queda intacta. Si rompe producción, una vuelta atrás automática devuelve las versiones viejas del plugin; en la última ejecución tardó 63,0 segundos.

### ¿Cómo es el informe mensual del plan de cuidado web?

Es un PDF en español e inglés, generado por el mismo script que un panel multi-sitio. Los archivos de muestra de la ejecución demo están enlazados en la página.

### ¿Las revisiones del plan de cuidado incluyen pruebas de intrusión?

No. Solo revisiones pasivas, en sitios con autorización: accesibilidad con axe, cabeceras de seguridad que faltan, archivos expuestos como /readme.html y /xmlrpc.php, estado HTTP, TLS y DMARC.

### ¿Esto se probó en el WordPress de un cliente real?

No, en un sitio demo, «Clínica Veterinaria Sosúa (demo)», que corre en Docker como producción y staging. La actualización rota se simula con un mu-plugin que llama a una función inexistente.

### ¿Qué hace cada mes el ciclo automatizado de cuidado de WordPress?

Un script hace la copia y una prueba de restauración, tres escenarios de actualización, revisiones pasivas, un informe mensual en español e inglés y un panel multi-sitio.

### ¿Qué entra exactamente en cada copia de WordPress?

Todo el WordPress (núcleo, plugins, temas y subidas) más un volcado de la base de datos, con un hash SHA-256 en un manifiesto.

### ¿Por qué copiar todo WordPress y no solo wp-content?

Copiar solo wp-content no revertiría una actualización del núcleo. Copiar todo permite que la vuelta atrás devuelva núcleo, plugins y temas juntos.

### ¿Qué pasa si un archivo de copia está alterado o dañado?

No se restaura. Primero se comprueba el hash SHA-256, y una prueba confirma que una copia alterada se rechaza.

### ¿Puedo fiarme de una copia de WordPress que nunca se ha restaurado?

No del todo. Un hash solo muestra que el archivo no cambió; restaurarla y revisar el sitio es lo que demuestra que funciona, por eso cada copia se restaura en staging.

### ¿Dónde se guardan las copias en la demo y con clientes reales?

En la demo local, las copias van a una carpeta del anfitrión fuera de los contenedores. Con clientes, el plan es almacenamiento externo cifrado.

### ¿Qué es un sitio de staging y por qué probar ahí primero las actualizaciones de WordPress?

Staging es una copia privada del sitio en vivo. Las actualizaciones se prueban ahí primero, así un plugin que rompe algo falla en la copia y no delante de tus visitantes.

### ¿Cómo se mantiene la copia de staging igual a producción?

Antes de cada actualización, una copia nueva de producción se restaura en staging y se corrigen las URL del sitio para ese entorno.

### ¿Cómo decide el script que una actualización rompió el sitio?

Una prueba de humo comprueba que inicio, servicios, citas y contacto respondan HTTP 200, no muestren error fatal o crítico y que la portada tenga el título correcto.

### ¿Cómo funciona paso a paso la vuelta atrás automática de WordPress?

Se hace una copia justo antes de actualizar producción. Si la prueba de humo falla después, se restaura esa copia y se repite la prueba para confirmar que el sitio funciona.

### ¿Qué plugins se actualizaron en la ejecución demo?

Akismet pasó de 5.5 a 5.7.2 y Classic Editor de 1.6.3 a 1.7.0, ambas versiones reales de wordpress.org.

### ¿El ciclo también actualiza los temas y el núcleo de WordPress?

Sí. Actualiza plugins, temas y versiones menores del núcleo de WordPress, primero en staging y después en producción.

### ¿El plan de cuidado pasará mi sitio a una versión mayor de WordPress automáticamente?

No. El ciclo automático solo aplica actualizaciones menores del núcleo; el informe avisa cuando el sitio va atrasado, como la demo en 6.8.13 cuando la última era 7.1.5.

### ¿Por qué a veces una actualización de plugin rompe un WordPress?

Una versión nueva de un plugin puede llamar a código que tu PHP, tu WordPress u otro plugin no tienen, lo que causa un error fatal y la pantalla de error crítico. Ese es el caso que simula la demo.

### ¿Qué es un mu-plugin (must-use) de WordPress?

Un mu-plugin es un archivo PHP en wp-content/mu-plugins que WordPress carga solo y que no se puede desactivar desde el panel. La demo usa uno para simular una actualización rota.

### ¿Por qué simular una actualización rota en vez de usar un plugin roto real?

Reproduce lo que pasa cuando un plugin da error fatal al actualizar, sin depender de que exista una versión rota real en el momento de la prueba.

### ¿Qué revisiones pasivas de seguridad hace el plan de cuidado?

Cabeceras de seguridad que faltan, archivos expuestos comunes, si la API de WordPress lista nombres de usuario y la versión de WordPress anunciada frente a la última publicada.

### ¿Qué archivos expuestos busca la revisión pasiva?

/.env, copias de wp-config.php, /.git/HEAD, /readme.html, /wp-content/debug.log y /xmlrpc.php.

### ¿Por qué conviene ocultar readme.html y xmlrpc.php en WordPress?

readme.html puede revelar datos de la instalación, y xmlrpc.php es un blanco frecuente de intentos de acceso y abuso cuando el sitio no lo necesita. El informe demo pone bloquear ambos como siguiente paso.

### ¿Por qué es un problema que la API REST de WordPress liste los usuarios?

Los nombres de usuario públicos le dan a un atacante la mitad del acceso. El sitio demo los exponía, y bloquear la lista pública de usuarios está en el plan del informe para el mes siguiente.

### ¿Qué cabeceras de seguridad faltaban en el WordPress demo?

Content-Security-Policy, X-Content-Type-Options, Referrer-Policy, Permissions-Policy y X-Frame-Options o frame-ancestors. Añadirlas en el servidor web está en el plan del mes siguiente.

### ¿Por qué un informe de cuidado web revisa DMARC?

DMARC le dice a los servidores de correo qué hacer con los mensajes que falsifican tu dominio, así que protege tu correo y tu reputación. La revisión lee la política DMARC del dominio por DNS.

### ¿Qué diferencia hay entre DMARC p=quarantine y p=reject?

Con quarantine, el correo que falla DMARC suele ir a spam; con reject, el servidor receptor lo rechaza. El sitio revisado en la demo usa quarantine.

### ¿Cómo funciona la revisión de TLS y cuándo da aviso?

Abre una conexión TLS normal, como un navegador, y cuenta los días que faltan para que caduque la conexión segura; menos de 14 días se marca como problema.

### ¿Cómo se mide la disponibilidad en el informe de cuidado?

Cada revisión registra el estado HTTP y el tiempo de respuesta del sitio; un estado 200 cuenta como disponible.

### ¿Cómo se revisa la accesibilidad de un WordPress en el plan de cuidado?

axe-core revisa WCAG 2.2 AA en las plantillas clave mediante Playwright. En la demo encontró 3 problemas graves, como una lista que contenía elementos que no eran de lista.

### ¿El plan de cuidado escanea puertos o intenta entrar al sitio?

No. No hay escaneo de puertos, fuerza bruta ni pruebas de intrusión; solo revisiones pasivas en sitios que el dueño ha autorizado.

### ¿El informe mensual es una auditoría de seguridad que puedo presentar como prueba de cumplimiento?

No. El informe documenta revisiones pasivas en un momento dado y aclara que no es una prueba de intrusión ni una constancia formal de ningún tipo.

### ¿Qué recomienda hacer el informe para el mes siguiente?

Termina con una lista corta de acciones; en la demo: añadir las cabeceras de seguridad que faltan, bloquear readme.html, xmlrpc.php y la lista pública de usuarios, y corregir los problemas graves de accesibilidad del tema.

### ¿Qué muestra el panel multi-sitio?

Una fila por sitio con disponibilidad, días de TLS, resultado de la restauración, resultado de las actualizaciones, problemas de axe, hallazgos de seguridad pasiva y política DMARC.

### ¿Qué sitios aparecen en el panel de la demo?

El WordPress demo, «Clínica Veterinaria Sosúa (demo)», y studio.jeiperdservices.com, sitio propio de Jeremy, que solo recibe revisiones pasivas.

### ¿Por qué incluir el sitio propio de Jeremy en el panel?

La demo corre en un dominio .test, así que hacía falta un sitio real autorizado para mostrar datos reales de TLS y DMARC.

### ¿Cuánto tarda en correr un ciclo completo de cuidado?

Unos 20 minutos en la demo, sobre todo por las copias. La prueba de restauración en sí tardó 1,17 minutos.

### ¿Qué versiones de WordPress y de base de datos usa la demo en Docker?

Imágenes oficiales: WordPress 6.8 con PHP 8.3, wp-cli y MariaDB 11.4, con producción y staging en contenedores separados.

### ¿Puedo correr los scripts del plan de cuidado en mi computadora?

Sí. Con Python y Docker, los comandos del README levantan producción y staging, ejecutan el ciclo completo y generan el informe y el panel.

### ¿La automatización del plan de cuidado sirve para sitios que no son WordPress?

Todavía no. Los adaptadores para Next.js y sitios estáticos están en pendientes; hoy el ciclo está hecho para WordPress.

### ¿El ciclo de cuidado ya está programado para correr solo?

Todavía no. El calendario previsto es revisiones semanales, copias diarias y restauración e informe mensuales, y figura como pendiente.

### ¿La versión en español del informe mensual está traducida del todo?

Casi. Las descripciones de axe en el informe en español siguen en inglés, y traducirlas está en la lista de pendientes.

### ¿Cómo se manejan las contraseñas del administrador y de la base de datos en la demo?

Son aleatorias y se guardan en un archivo .env fuera de git, y una prueba comprueba que no haya contraseñas escritas en el código.

### ¿Cuáles son los límites conocidos de los resultados de la demo?

Las copias quedaron en una carpeta local del anfitrión, la actualización rota es simulada y la revisión TLS del sitio propio miró el dominio principal, no el subdominio exacto.

### ¿Hay un video del ciclo de cuidado funcionando?

Sí. En la página hay un video de 75 segundos con subtítulos en español e inglés, junto con los informes PDF y el panel.

### ¿Cómo contrato un plan de cuidado web basado en esta automatización?

La página enlaza al negocio construido sobre esto, el plan de cuidado web (N9), donde se ofrece el servicio. También puedes escribir a jeremy@jeiperdservices.com o por WhatsApp.

### ¿La página del caso de estudio es accesible?

Sí. axe encontró 0 problemas en las páginas en español e inglés, en modo claro y oscuro, sin scroll horizontal en móvil.

### ¿Por qué restaurar la copia de prueba en staging y no en producción?

Restaurar en staging demuestra que la copia funciona sin tocar el sitio en vivo, y después la copia restaurada se compara con el manifiesto en título, páginas y entradas.
