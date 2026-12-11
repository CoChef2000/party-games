# Party Minigames

Minigames für 1 bis 6 Spieler. Dieses Repository wird direkt von GitHub Pages ausgeliefert.

- Quelle ist `quelle/original.html` (Kopie des claude.ai-Artefakts).
- Nach jeder Änderung im Repo-Stamm: `python3 tools/patch.py quelle/original.html index.html`
  Das erzeugt `index.html` und `sw.js` mit neuer Versionsnummer. Beide nicht von Hand ändern.
- Icons neu erzeugen: `python3 tools/gen_icons.py .` (braucht `cairocffi`)

## Rechtliches

© 2026 Oliver Kring. Alle Rechte vorbehalten, siehe `LICENSE`.

## Raum-Server

`server/` ist der Cloudflare Worker fuer den Online-Modus. Er leitet nur weiter; Spielaenderungen betreffen ihn nicht.
Test lokal: `npx wrangler dev -c server/wrangler.jsonc`

Live: `wss://party-games-server.kbebjo.workers.dev/r/CODE` (Cloudflare Workers Builds, Stammordner `/server`, Watch-Pfad `server/*`).
