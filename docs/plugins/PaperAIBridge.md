# FestasAIBridge (früher „PaperAIBridge")

**Survival-Bridge · öffentliches Repo `Festas/FestasAIArchitect` (`plugins/paper-ai-bridge`) · Redis**

## Zweck und Status

Das Paper-Plugin `FestasAIBridge` liefert Gelände-Snapshots und Claim-Status (Lands + WorldGuard)
für den externen Mineflayer-Bot und unterstützt geprüfte Bauaktionen. Der Bot verbindet sich als
eigener, regulär authentifizierter Spieler über Velocity. `assist` und `inscribe` setzen jeweils
einen Block in Botnähe, sind aber nicht Teil des `build.apply`-Undo-Journals.
Unklare oder fehlende Schutzdaten werden immer als `unknown` gemeldet (fail-closed).

## Wo (Server & Config-Pfade)

- `survival/plugins/FestasAIBridge/config.yml`: produktive Konfiguration. Redis `172.18.0.1:6380`
  (wie LuckPerms), Benutzer `ai_bridge`, `key-prefix: festas:ai`, Siedlungsgrenzen in Welt `world`
  innerhalb der Live-WorldBorder mit 256 Blöcken Spawnabstand, Y −64…319. Das Passwort steht im Repo nur als Platzhalter
  `__AI_BRIDGE_REDIS_PASSWORD__`; `deploy-survival.yml` ersetzt ihn aus dem Secret
  `AI_BRIDGE_REDIS_PASSWORD` und bricht ab, wenn das Secret fehlt oder ungültig ist.
- `claimProtection.bot-uuid` ist die beim Survival-Login bestätigte UUID von FestasArchitect.
  Bei Kontowechsel auch `Skript/scripts/architect_guard.sk` anpassen. Die Bridge liest die
  Konfiguration beim Start. Die UUID ist keine Bau- oder Claim-Freigabe.
- Nur auf Survival unterbindet `architect_guard.sk` abbrechbare Schadensereignisse für den
  Bot (inklusive Ertrinken) und seine direkten Angriffe auf Spieler. Keine OP-, Creative-
  oder Bypass-Rechte. Der Schutz ersetzt weder einen begehbaren Startpunkt noch eine
  freigegebene Testwelt. Direkte Lebenspunktänderungen durch Plugins sind nicht abgedeckt.
  Gezieltes Laden: `sk reload architect_guard`, Abschalten: `sk unload architect_guard`.
- JAR: Workflow **Deploy FestasAIBridge JAR (survival)** (`deploy-ai-bridge.yml`, alle vier Stunden oder manuell) baut das
  Plugin aus einem Commit von `Festas/FestasAIArchitect`, prüft SHA-256, sichert eine vorhandene JAR
  nach `plugins/FestasAIBridge/jar-backups/`, stellt Updates in `plugins/update/` bereit und schreibt `INSTALLED_VERSION`. Aktiv ab dem nächsten
  Survival-Neustart (täglich 03:55 Europe/Berlin). Der normale Survival-Deploy schließt JARs aus.
  `diagnose` meldet Status und Betriebsgrenzen der Bridge. Bei versehentlich vergebenem OP
  entzieht `diagnose` zusammen mit `remove_bot_op` dem dedizierten Bot den OP-Status live,
  ohne Survival neu zu starten. Die Bridge akzeptiert Operator-Konten nur mit
  `build.allow-operator-bot: true` (vom Eigentümer ausdrücklich freigegeben); ohne den Schalter bleibt sie fail-closed.

## Storage, Netzwerk & Secrets

- Namespace **`festas:ai:*`**, keine Pub/Sub-Kanäle. Keys: Stream `festas:ai:rpc:requests`
  (Consumer-Group der Bridge), `festas:ai:rpc:reply:<id>`, `festas:ai:rpc:lock:<id>`,
  `festas:ai:snapshot:<id>`, `festas:ai:public_status` (nur öffentliche Statusfelder).
- Das bestehende Redis dient auch LuckPerms und HuskSync; deren Benutzer `default`
  (`REDIS_PASSWORD`) behält volle Rechte. Die AI-Benutzer in `infra/redis/users.acl` werden vom
  Redis-Deploy **nur aktiviert, wenn alle drei Secrets** `AI_BRIDGE_REDIS_PASSWORD`,
  `AI_BOT_REDIS_PASSWORD`, `AI_STATUS_REDIS_PASSWORD` gesetzt sind (je 64 Hex-Zeichen); sonst
  bleiben sie `off`. Rechte (`infra/redis/render_acl.py`, geprüft in `infra/redis/tests/`):
  - `ai_bridge`: `festas:ai:rpc:*`, `festas:ai:snapshot:*`; `PING SELECT GET SET DEL XREADGROUP
    XAUTOCLAIM XACK XTRIM XGROUP CREATE XINFO GROUPS`.
  - `ai_bot`: `XADD` nur auf `festas:ai:rpc:requests`, nur lesend `GET` auf Replies/Snapshots, isolierter `SET`-Selektor für `festas:ai:public_status`.
  - `ai_status`: nur `GET festas:ai:public_status`.
  Keine Admin-Befehle, kein Scripting, kein Pub/Sub, keine Fremd-Keys.
- `infra/redis/docker-compose.redis.ai.yml` ist ein optionaler Netzwerk-Overlay für einen
  Compose-Stack (Alias `redis:6379`) und wird nur mit explizitem `ai_network`-Input eingebunden.
  Kein Port wird öffentlich veröffentlicht. Siehe [SECRETS.md](../../SECRETS.md).

## Bot-Zugang und Schutz

1. **Versionen und Routing:** Der Server läuft auf Paper 26.2, während der Chat-Pilot Mineflayer
   mit Protokoll 1.21.4 verwendet. Der manuelle Workflow
   `.github/workflows/install-via-protocol.yml` installiert ausschließlich auf Velocity die
   offiziellen ViaVersion- und ViaBackwards-JARs 5.13.0. Die Downloads sind auf feste SHA-256-
   Hashes gepinnt und werden vor dem Kopieren geprüft; vorhandene gleichnamige JARs werden
   gesichert. ViaBackwards benötigt ViaVersion. Die Upstream-Releases nennen Unterstützung bis
   Minecraft 26.4; das ist ein Kompatibilitätshinweis, aber kein Live-Test dieser Serverkette.
   Der Workflow startet Velocity nicht neu: Ein Neustart trennt alle verbundenen Spieler und
   braucht eine vorherige Betreiberwarnung bzw. ein Wartungsfenster. Erst danach die tatsächliche
   Verbindung **1.21.4 → Velocity → Lobby → Survival 26.2** unabhängig prüfen. Velocity nutzt
   Online-Mode und routet neue Verbindungen zunächst in die Lobby. Kein globales Routing ändern.
2. **Reconnect und Betrieb:** Velocity setzt `login-ratelimit = 3000` ms, Survival in `bukkit.yml`
   `connection-throttle: 4000` ms. Exponentielles Reconnect-Backoff mit Jitter oberhalb beider
   Werte und Behandlung des täglichen Survival-Neustarts um 03:55 Europe/Berlin vorsehen; die
   effektive Wirkung hinter dem Proxy testen. Keine globalen Limits für den Bot deaktivieren.
3. **AFK und Chat:** CMI markiert nach 300 s als AFK; der Standard-Kick nach 1.800 s greift ab
   10 Spielern, wenn Auto-AFK für den Spieler gilt. Effektive Rechte und Verhalten live prüfen;
   falls nötig nur eine dokumentierte, versionsgeprüfte CMI-Ausnahme für die dedizierte
   LuckPerms-Gruppe setzen, keine globale AFK-Abschaltung. CMI-Chatfilter bleiben aktiv; der Bot
   sollte Chat sparsam nutzen. ForceResourcepacks fordert global ein Pack an und weist Survival
   ein eigenes Pack zu; Annahme/Verarbeitung durch Mineflayer und den Lobby-zu-Survival-Wechsel
   testen, statt eine globale Ausnahme einzurichten.
4. **Bauen absichern:** Separates Konto und minimal berechtigte, Survival-kontextgebundene
   LuckPerms-Gruppe verwenden, OP nur mit ausdrücklicher Freigabe des Eigentümers (`build.allow-operator-bot`),
   kein Wildcard- oder globales Schutz-Bypass-Recht.
   Baurechte explizit nur in der dafür freigegebenen Region/Claim bzw. dem Plot gewähren und
   Lands, WorldGuard und ggf. PlotSquared gemeinsam prüfen. Die Bridge-Grenzen schützen allein
   **nicht** gegen Bauaktionen des Spielers außerhalb der Zone. Bei widersprüchlichen oder
   fehlenden Schutzdaten nichts bauen; Grenzen und Claims auch serverseitig durchsetzen.
5. **Last & Threading:** `minimum-tps: 18.0`, höchstens 90 RPCs pro Minute ab 0.3.0, zwei Snapshot-Jobs,
   16 Chunks je Anfrage, zwei Chunks je Tick, 65.536 Positionen pro Aufnahme. Chunk-/Schutz-APIs und
   Weltänderungen laufen auf dem Hauptthread; Snapshot-Auswertung, Journal- und Redis-I/O sind
   asynchron. Auch reine Luftvolumen sind nach einem Abriss gültige Antworten. Paper konfiguriert
   ein allgemeines Packet-Limit von 500 pro 7 Sekunden mit Kick; `place_recipe` ist gesondert
   begrenzt. Ein eigenes BlockPlace-Limit war in den geprüften Paper-Configs nicht erkennbar.
   Bau- und Paketfrequenz konservativ halten und live beobachten, keine pauschalen Bypässe vergeben.

## Architect-Schreibpfad (autonomes Bauen)

Ab FestasAIArchitect#38/#43 kann die Bridge serverseitig bauen (`build.apply`/`build.undo`), ohne Creative
oder Chat-Befehle für den Bot. OP hat der Bot auf ausdrückliche Anweisung des Eigentümers; die Bridge nimmt
ein Operator-Konto nur mit `build.allow-operator-bot: true` an (Standard `false`). OP ändert den Schreibpfad
nicht: Weltblöcke ändert weiterhin nur die Bridge. In `survival/plugins/FestasAIBridge/config.yml`:

- `architect.zone`: Starttal (`world`, X −10316…−9805, Z 9764…10275). Bei `world-border-mode: true` gelten die Live-WorldBorder und der Spawnabstand. PlotSquared-Welten bleiben ausgeschlossen.
- `build.enabled: true`, `allowed-materials` (Bau-Palette ohne Container, Redstone, TNT, Flüssigkeiten),
  `replaceable-materials` (natürliches Terrain/Vegetation, das überbaut werden darf), `allow-clearing`
  (Luft über ersetzbarem Terrain oder eigenen Blöcken).
- Jeder v2-Batch prüft erneut Zone, Lands/WorldGuard-Claims (nur `allowed`, sonst Abbruch), Spieler im
  Zielvolumen, geladene Chunks und TPS ≥ 18; Vorher-Zustände landen im Undo-Journal
  (`plugins/FestasAIBridge/`).
- **Not-Aus:** `/architect pause|resume|status|undo <jobId>` mit `festas.architect.admin`
  (nur Admin/Owner, nie dem Bot). Pause bleibt über Neustarts erhalten.

### Ab FestasAIBridge 0.3.0

Die Bridge verarbeitet v2-Aufträge in adaptiven Teilmengen, maximal 128 Blöcke pro Tick.
Gemessener Zeitbedarf je Block und Paper-MSPT bestimmen die nächste Größe. Die Obergrenze ist
keine garantierte Rate. Bei Rückbau und Gerüstabbau prüft Paper `expectedMaterial` zusätzlich zum
Journal. `displace-water` erlaubt nur feste Rumpf- und Pfeilermaterialien statt Wasser, kein Entleeren
von Gewässern. Ackerboden, Feldfrüchte und Schienen gehören zur Survival-Palette.
Der Bot übersetzt `chain` (Client 1.21.4) beim Schreiben zu `iron_chain` (Paper 26.2).
Nach erfolgreichen Schreib- und Leseschritten wartet er je zwei Sekunden. Mit `frontier` sind
das bis zu 60 RPCs pro Minute. Dazu kommen 18 Aufnahmen je 3×3-Vermessung und einzelne
Chat-/Bewegungsaufrufe. **Die ältere Bridge akzeptiert maximal 30:** Die neue Konfiguration
zusammen mit der 0.3.0-JAR aktivieren, nicht alleine neu laden.

`architect status` meldet mit `bot_in_survival` den gerade von Paper erkannten Bauakteur
(richtige UUID, online, lebend, Survival-Modus, richtige Welt und kein OP; mit `allow-operator-bot` ist OP erlaubt). Die Diagnose
benötigt weder Koordinaten noch alte Anmeldemeldungen. `bridge_perf` liefert die durchschnittliche Tickzeit
in Mikrosekunden, Ein-Minuten-TPS × 100, nächste adaptive Teilgröße, tatsächlich geschriebene
v2-Blöcke ohne Undo und die längste gemessene Teilverarbeitung in Mikrosekunden seit Start.
Die Teilverarbeitung schließt die asynchrone Journalwartezeit aus. Für Fortschritt zwei Proben
desselben Serverstarts vergleichen, nicht den Staging-Zeitstempel.

`living-details` schaltet **separate** `build.apply`-Aufträge v3 nach der Bauabnahme frei:
Biome in 4³-Zellen, Bewohner (Schaf, Kuh, Dorfbewohner), verfasste Bücher auf neuen Lesepulten und
Wasser/Lava in geschlossenen, verglasten Steinziegelkanälen. Kein freies NBT, kein Zugriff auf
fremde Inventare. Die Bridge prüft den eigenen Unterbau und die Live-Bedingungen je Detail.
Diese Schritte sind nicht per v2-Undo rückgängig zu machen. Die Bridge erkennt Wiederholungen
anhand des Istzustands bzw. persistenter Chunk-Quittungen für Bewohner und Lesepulte.

Der JAR-Workflow prüft vor dem Build den erfolgreichen KI-CI-Lauf für genau den ausgecheckten
`main`-Commit. `INSTALLED_VERSION` allein beweist keine Aktivierung. Nach einem Neustart mit
`diagnose` die Prüfsumme der **aktiven** JAR, die Plugin-Version, `bridge_enabled`, `bridge_loaded`
und den Zustand von `architect status` prüfen. Ältere Bridges verstehen weder v3 noch die erweiterte
v2-Bedingung. Beide neuen Schalter sind im Plugin selbst standardmäßig deaktiviert.

### Ab FestasAIBridge 0.4.0: BlueMap-Atlas

Der Bot veröffentlicht sein Weltgedächtnis (Regionen, Bauten mit Grundriss, Routen, Chronik, Qualität) über
dieselbe Redis-Bridge mit der Operation `atlas.publish`. Die Bridge validiert streng (höchstens 8 Sets und
2000 Marker, Koordinaten innerhalb ±30 Mio., nur Klartext, Welt muss die Bridge-Welt sein), speichert das
Dokument atomar in `plugins/FestasAIBridge/atlas.json` und schreibt es als Marker-Sets `festas-atlas-*` auf alle
BlueMap-Karten dieser Welt. BlueMap ist optional (`paper-plugin.yml`, `required: false`): ohne BlueMap bleibt es
bei der Speicherung. Der Atlas ändert keine Blöcke und braucht weder Claims noch Bau-Freigabe; er ist unabhängig
von `/architect pause` und per `atlas.enabled` (Plugin-Standard `false`, Produktion `true`) abschaltbar
(Antwort dann `PAUSED`). Popups werden serverseitig erneut HTML-escaped. Marker liegen nur im BlueMap-Speicher
und werden bei jedem `BlueMapAPI.onEnable` aus `atlas.json` wiederhergestellt.

Log: `Architect atlas enabled; BlueMap found.` (oder `not found`), die Zeile `Bounded Paper bridge enabled …`
endet mit `atlas=<true|false>`. `diagnose-ai-bridge.sh` meldet `bridge_atlas`, `atlas_bluemap` und Größe/Alter
von `atlas.json` (nie den Inhalt). **Die ältere Bridge kennt `atlas.publish` nicht**: Der Bot meldet dann
`Architect atlas unavailable` und versucht es nach 5 Minuten erneut, Bauen und alles andere bleibt unberührt.

### Ab FestasAIBridge 0.5.0: Spur des Architekten

Mit `atlas.trail: true` (Plugin-Standard `false`, Produktion `true`; setzt `atlas.enabled` und
`claimProtection.bot-uuid` voraus) zeichnet die Bridge den Weg **ausschließlich des Architekten-Kontos** als Linie in das
BlueMap-Set `festas-trail`. Es wird kein anderer Spieler gelesen oder gezeigt: Die Suche läuft nur über die
konfigurierte UUID. Alle 5 Sekunden eine Position, Schritte unter 1,5 Blöcken zählen nicht, ein Sprung über 48 Blöcke
oder ein Weltwechsel beginnt eine neue Spur; höchstens 256 Punkte im Speicher, 64 Eckpunkte im Marker. Das Set liegt
bewusst außerhalb von `festas-atlas-*`, ein neuer Atlas entfernt es also nie. Nichts wird gespeichert; nach einem
Neustart beginnt die Spur neu. Log: `Architect trail enabled for the configured architect account only.`, die Zeile
`Bounded Paper bridge enabled …` endet mit `trail=<true|false>`; `diagnose-ai-bridge.sh` meldet `bridge_trail` und
`trail_sampler`. Ein älteres JAR ignoriert den unbekannten Schlüssel.

### Ab FestasAIBridge 0.6.0: Bulk-Stamps und Weltkarte

Beides braucht **keine neuen Config-Schlüssel**; es gelten `build.*` (Erlaubnisliste, `architect.zone`, Claims, Marker),
`performance.requests-per-minute` (90, für alle Familien zusammen) und `performance.max-concurrent-snapshot-jobs` (2).

* **`build.stamp`** (Schreibpfad v4) setzt eine ganze Kachel (bis 120.000 Blöcke) mit einer Anfrage. Die Bridge prüft
  einmal vorab (Palette gegen `build.allowed-materials`, Claims je Säule und Abschnitt, Spielermarker je Chunk) und setzt
  die Blöcke in Haupt-Thread-Scheiben, deren Zeitbudget der durchschnittlichen Tickzeit folgt (14 ms je Tick bei unter 20 ms,
  dann 8, 4 und 1,5 ms, ab 46 ms nur 0,5 ms); höchstens 128 Chunks je Stamp. Blöcke, die sie nicht ändern darf (Claim, Spielerbau, Marker,
  Spieler im Weg), zählt sie als `refusedBlocks`, ohne den Stamp abzubrechen; Flüssigkeiten lässt sie nie ab. Es gibt
  **kein Undo-Journal** (uneingeschränkte Sandbox auf ausdrücklichen Wunsch des Eigentümers); wiederholte Stamps setzen nur,
  was fehlt. Läuft ein `build.apply`-Job, antwortet die Bridge mit `LIMIT`, und umgekehrt.
* **`world.index`, `world.macro`, `world.columns`** lesen die Welt ohne Bot in der Nähe: die Regionsdateien (Liste, Größe,
  Zeit), je Region 16 × 16 Zellen zu 32 × 32 Blöcken (Höhe, Wasser, Rauheit, Bäume, Bebauung, Biom, Schutz) und exakte Säulen
  eines Rechtecks. Sie laden Chunks nur, wenn sie schon erzeugt sind (`getChunkAtAsync(.., false)`), erzeugen also nichts,
  und arbeiten mit höchstens 8 ms je Tick; bei TPS unter `minimum-tps` antworten sie `LIMIT`. Ist der Weltordner nicht
  lesbar (andere Verzeichnisstruktur), liefert `world.index` eine Probeliste um den Spawn (`source:"probe"`).
* **`world.pregen`** startet **Chunky** mit festen Befehlen (`chunky world|center|radius|shape circle|pattern concentric|start`),
  Radius 64–2048, Mitte innerhalb der Weltgrenze, 120 s Abkühlzeit; es gibt keinen frei wählbaren Konsolenbefehl. Ohne
  das Plugin Chunky antwortet die Bridge `UNLOADED`.
* Diagnose: `bridge_perf=… placed:N peak_slice_us:N stamped:N` (`stamped` zählt die per Stamp gesetzten Blöcke). Ein
  älteres JAR kennt weder `build.stamp` noch `world.*`: Der Bot fällt dann für 15 Minuten auf den Läufer-Pfad und die
  Erkundung zu Fuß zurück; nichts bricht ab. Ablauf, Verträge und Grenzen: `docs/GIGABUILD.md` und
  `docs/DATA_CONTRACTS.md` im Repository `FestasAIArchitect`.

Config und JAR werden erst beim nächsten Survival-Neustart aktiv. Mit der Workflow-Option
`restart_survival` warnt `scripts/restart-survival.sh` die Spieler 2 Minuten vorher, speichert und startet
Survival sofort über die lokale Wings-API neu (Fallback: CMI `RestartWarning`). `build.reach: 48` erlaubt
der Bridge, verifizierte Blöcke bis 48 Blöcke um den Bot zu setzen.

## Website-Status (später, nicht aktiviert)

Das bestehende Muster: `tools/plan-players-export/` exportiert Plan-Daten atomar als JSON in
das gemeinsame Website-Datenverzeichnis; `docker-compose.web.yml` bindet dieses für `/api`
read-only ein. `website/api/players.json` ist ein Repository-Beispiel, nicht der produktive
Live-Output.

Ein späterer separater Exporter kann mit eigener Redis-ACL **nur `GET festas:ai:public_status`**
ausführen, JSON streng auf eine explizite Allowlist öffentlicher Felder (Projekt, Fortschritt
0–100, begrenzte Chronik, Zeitstempel) sowie Größe und Typen prüfen und atomar eine eigene
Statusdatei in das bestehende Datenverzeichnis schreiben. Fehlende, fehlerhafte oder veraltete
Daten als nicht verfügbar kennzeichnen; keine Rohdaten, Secrets, Fehlerdetails oder HTML
durchreichen. Website-Ausgabe als Text behandeln. Redis bleibt für die Website selbst unzugänglich;
Frontend und Exporter werden hier noch nicht geändert.

## Betrieb, Rollback und Rotation

1. Redis-Deploy ersetzt den Container: kurze Reconnects für LuckPerms/HuskSync einkalkulieren,
   danach Legacy-PING, LuckPerms-Messaging und HuskSync-Wechsel prüfen.
2. Rollback: Bot stoppen, ein AI-Secret entfernen und Redis neu deployen (alle AI-Benutzer wieder
   `off`); `FestasAIBridge.jar` entfernen oder aus `jar-backups/` zurückspielen. Kein `FLUSH*`.
3. Rotation: Secrets in **beiden** Repos (Server- und AI-Repo) gleich aktualisieren, Redis-Deploy,
   Survival-Deploy und Bot-Deploy ausführen, Survival neu starten.

## Referenzen

[README (Wissensbasis)](README.md) · [LuckPerms](LuckPerms.md) · [CMI](CMI.md) ·
[Lands](Lands.md) · [WorldGuard](WorldGuard.md) ·
[Redis-Betrieb](../../infra/redis/README.md) · [Architektur](../ARCHITECTURE.md)
