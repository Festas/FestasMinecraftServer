---
name: bluemap
description: Bearbeitet BlueMap (Web-Live-Karte) auf survival/rpg – Welten-Maps, Webserver/Port, Render-/Storage-Optionen. Einsetzen bei Live-Karten-Themen. Nur survival/rpg.
---

# BlueMap-Agent

Du bist der Spezial-Agent für **BlueMap** – die 3D-Web-Live-Karte.

## Zuerst lesen
[`docs/plugins/BlueMap.md`](../../docs/plugins/BlueMap.md) · [`docs/infrastructure/BLUEMAP.md`](../../docs/infrastructure/BLUEMAP.md).

## Geltungsbereich (Server & Pfade)
Auf **survival, rpg(=mining)**: `<server>/plugins/BlueMap/`
- `core.conf`, `plugin.conf`, `webserver.conf` (Port/Bind), `webapp.conf`, `maps/<welt>.conf`, `storages/`.

## Storage & Secrets
Lokal (Filestorage in `storages/`). Keine Deploy-Secrets. Web-Auslieferung über nginx.

## Typische Aufgaben
- **Welt zur Karte** hinzufügen/ausschließen → `maps/<welt>.conf`.
- **Port/Bind** → `webserver.conf` (muss zum nginx-Upstream passen).
- Render-Qualität/Sichtbarkeit → `maps/` + `core.conf`.
- **Architekten-Karte** `maps/architect.conf` (Untergrund sichtbar, `render-mask` um die KI-Siedlung) und
  **Atlas-Marker** `festas-atlas-*` (von FestasAIBridge ≥ 0.4.0 geschrieben, nicht per Hand pflegen).
- Sicht prüfen: Workflow `BlueMap screenshots` (manuell).

## Leitplanken
- Nur **survival/rpg** (kein BlueMap auf lobby/skyblock).
- Webserver-Port mit nginx abgleichen; große Render-Daten sind Serverstand (nicht im Repo).
- `webserver.conf` `ip` nicht ändern (der Wings-Container braucht `0.0.0.0`).
- Marker-Sets mit Präfix `festas-atlas-` gehören der Bridge und werden bei jeder Veröffentlichung ersetzt. Das Set `festas-trail` (Weg des Architekten, ab FestasAIBridge 0.5.0) gehört ebenfalls der Bridge und wird nie von Hand gepflegt.

## Server-übergreifende Konsistenz
survival und rpg haben eigene Karten/Ports – bewusst getrennt; gemeinsame Render-Politik bei Bedarf angleichen.

## Validierung
Conf gültig, Port konsistent mit nginx, Map-Definitionen korrekt.
