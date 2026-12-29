# Cartells de partit · Penya Barcelonista La Vilavella

Cada dia GitHub Actions mira el calendari del primer equip. Si demà hi ha partit
de pagament, fa el cartell 1080x1080, el posa en una pàgina per al mòbil i obri
una incidència, que arriba per correu. No es publica res sol.

- Publicar: respondre `publica` a l'avís (només l'amo). Claus als secrets
  `FB_PAGE_TOKEN` i `IG_TOKEN` (usuari de sistema, app «Cartells Penya»).
- Provar-ho: Actions → «Cartell del partit» → Run workflow (es pot posar un dia).
- Canviar el disseny: `disseny_final` a `dissenys.py`.
- Canviar quant abans obri la seu: `MINUTS_ABANS` a `cartell.py`.
- Canals que es consideren en obert: `EN_OBERT` a `cartell.py`.
