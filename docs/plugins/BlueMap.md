# BlueMap

**Web-Live-Karte · survival / rpg(mining) · lokal (Filestorage)**

## Zweck
BlueMap rendert eine 3D-Web-Live-Karte der Welten und stellt sie über einen Webserver bereit
(hinter nginx). Genutzt für survival und rpg(mining).

## Wo (Server & Config-Pfade)
Auf **survival** und **rpg(mining)**: `<server>/plugins/BlueMap/`
- `core.conf` – Kern-Optionen · `plugin.conf` – Plugin-Verhalten
- `webserver.conf` – **Webserver/Port** · `webapp.conf` – Web-App
- `maps/` – **pro Welt eine Map-Config** · `storages/` – Speicher-Backends

## Storage & Secrets
Lokal (Filestorage in `storages/`). Keine Deploy-Secrets. Auslieferung im Web über nginx (siehe
`docs/infrastructure/BLUEMAP.md`).

## Wichtige Einstellungen / typische Aufgaben
- **Welt zur Karte hinzufügen/ausschließen** → `maps/<welt>.conf`.
- **Port/Bind** → `webserver.conf` (muss zum nginx-Upstream passen).
- Render-Qualität/Sichtbarkeit → `maps/` + `core.conf`.
- **Architekten-Karte:** `survival/plugins/BlueMap/maps/architect.conf` rendert die Hauptwelt ein zweites Mal,
  nur im 3000×3000-Block-Kasten um die KI-Siedlung (`render-mask`), und blendet **keine** Höhlen aus
  (`remove-caves-below-y: -10000`). Die Karte `world` versteckt beleuchtete Räume unter Y 55, dort wären
  Minen, Katakomben und Kavernenstädte des Architekten unsichtbar. Wächst die Siedlung über den Kasten,
  die `render-mask`-Werte erweitern. Wirksam nach Survival-Neustart oder `/bluemap reload`; der erste
  Render braucht Zeit (`render-thread-count: 1`).
- **Architekten-Atlas:** FestasAIBridge ≥ 0.4.0 legt Marker-Sets `festas-atlas-*` (Regionen, Bauten, Routen,
  Chronik, Qualität) auf alle Karten der Welt `world`. Quelle, Vertrag und Sicherheit stehen in
  [`docs/plugins/PaperAIBridge.md`](PaperAIBridge.md). Marker liegen nur im Speicher von BlueMap; die
  Bridge hält sie in `plugins/FestasAIBridge/atlas.json` und wendet sie bei jedem BlueMap-Start/`/bluemap reload`
  erneut an. Eigene Marker-Sets anderer Plugins oder aus `marker-sets` bleiben unberührt, nur
  `festas-atlas-*` wird ersetzt.
- **Screenshots ohne Spieler:** Workflow `BlueMap screenshots` (`.github/workflows/bluemap-shots.yml`,
  nur manuell) fotografiert die öffentliche Karte aus vier Richtungen plus Flachansicht und zählt die
  Marker-Sets. Ergebnis als Artefakt `bluemap-shots` (7 Tage).

## Cross-Server / Gotchas
- Vorhanden auf **survival + rpg**; skyblock/lobby ohne BlueMap.
- Webserver-Port mit nginx-Konfiguration abgleichen; große Render-Daten in `web/` sind Serverstand
  (nicht im Repo).

## Custom Agent
[`.github/agents/bluemap.agent.md`](../../.github/agents/bluemap.agent.md)

## Referenzen
[README (Wissensbasis)](README.md) · [`docs/infrastructure/BLUEMAP.md`](../infrastructure/BLUEMAP.md)
