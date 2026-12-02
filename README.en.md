# PP26 · Automated, tested website care plan

Proof of work for the N9 business. A demo WordPress ("Clínica Veterinaria Sosúa (demo)") runs in Docker as production and staging. One script runs the monthly cycle and proves it: backup and restore test, three update scenarios (breaks staging → production untouched; breaks production → automatic rollback in 63 s; normal update), passive checks, an EN/ES monthly report and a multi-site dashboard.

Case study: https://pp26-plan-cuidado-web.vercel.app/ · Results in `verificacion/resultados.json`. axe 0 on the case-study site; 5/5 offline tests.

Author: Jeremy López · Jeiperd Solutions · MIT License
