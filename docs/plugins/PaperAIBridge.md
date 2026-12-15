# PaperAIBridge (geplant)

**Lesende Survival-Bridge · privates Companion-Repo `Festas/FestasAIArchitect` · Redis**

## Zweck und Status

Das geplante Paper-Plugin soll Gelände-Snapshots, Biome und geschützte Spieler-Zonen für einen
externen Mineflayer-Bot bereitstellen, **ohne die Spielwelt zu verändern**. Der Bot verbindet sich
als eigener, regulär authentifizierter Spieler über Velocity und führt Bauaktionen selbst aus.
Die Bridge ist nur in Bezug auf die Spielwelt lesend; sie muss für Antworten auch Redis schreiben.

Im öffentlichen Repo liegt **nur eine deaktivierte Entwurfsvorlage**, keine Plugin-JAR oder
Implementierung. Schema, Env-Auflösung, TPS-Limits, Schutzabfragen und Fehlerverhalten müssen im
privaten Plugin erst implementiert und mit diesem Vertrag abgeglichen werden. `enabled: false`
allein ist ohne diese Implementierung keine durchgesetzte Sicherheitsgarantie.

## Wo (Server & Config-Pfade)

- `survival/plugins/PaperAIBridge/config.yml`: vorgeschlagene, deaktivierte Vorlage. `world` und
  alle sechs Grenzen sind absichtlich `null`; gültige, explizite Grenzen und eine Welt festlegen.
  Ungültige/fehlende Werte, fehlende Secrets oder nicht verfügbare Schutzdaten müssen das Plugin
  fail-closed deaktivieren, niemals den gesamten Serverbereich freigeben.
- Die private Deployment-Pipeline muss eine passende `paper-ai-bridge.jar` bereitstellen. Dieses
  Config-Repo liefert keine JAR aus. Repo → Survival ist additiv und schließt JARs aus; auch
  `sync-server-configs.yml` ist kein Plugin-JAR-Deployment. Ein Server → Repo-Sync kann lokal
  Dateien löschen, nicht aber die JAR auf dem Server. Details in den jeweiligen Workflows
  `deploy-survival.yml`, `copy-puginsfolder.yml` und `sync-server-configs.yml`.
- **Config-Overwrite:** Der Survival-Deploy kann die Vorlage auf dem Server überschreiben,
  insbesondere beim vollständigen Sync. Daher dort keine geheimen Werte manuell eintragen.
  Private Konfiguration und Aktivierung müssen deploy-sicher orchestriert werden; nach jedem
  öffentlichen Sync Konfiguration erneut validieren. Die Vorlage bleibt im Repo deaktiviert.

## Storage, Netzwerk & Secrets

- Reserviert: **`festas:ai:*`** für Keys und Pub/Sub-Kanäle; `festas:ai:public_status` ist
  ausschließlich für einen späteren öffentlichen Status vorgesehen. Keine Spieler- oder
  Accountdaten, Tokens, private Baupläne oder sonstige internen Daten in diesem Key ablegen.
- Das bestehende Redis dient auch LuckPerms und HuskSync. Es verwendet weiter `REDIS_PASSWORD`
  für den Legacy-ACL-Benutzer `default`, der aus Kompatibilitätsgründen volle Rechte auf Keys,
  Kanäle und Befehle behält. Dieser Benutzer ist keine Isolation. In
  `infra/redis/users.acl` sind `ai_bridge`, `ai_bot` und `ai_status` reserviert, aber **aus** und
  ohne erlaubte Befehle. Der private Plugin-Code und sein echtes Redis-Protokoll liegen nicht in
  diesem Repo. Daher werden keine Bridge-Kommandos, Key-Muster oder Pub/Sub-Kanäle geraten;
  AI-Benutzer dürfen erst aktiviert werden, nachdem der konkrete Vertrag geprüft und mit
  erlaubten RPC-/Snapshot-Aufrufen sowie Negativtests belegt ist. Ohne diesen Gate nicht aktivieren.
- `infra/redis/docker-compose.redis.ai.yml` ist ein optionaler Netzwerk-Overlay. Ein zusätzlicher
  Compose-Stack kann Redis über den Service-Alias `redis:6379` erreichen, wenn Redis einem
  gemeinsam genutzten, ausdrücklich als `external` deklarierten Docker-Netz beitritt. Das
  Netzwerk vorher auf dem Host anlegen und dessen tatsächliche Mitglieder prüfen. Der
  `deploy-redis`-Workflow bindet es nur bei einem expliziten manuellen `ai_network`-Input ein;
  Standard-Deploys und der Host-Port bleiben unverändert. Kein Port wird auf allen Interfaces
  oder ins Internet veröffentlicht. Zugriff auf das Netzwerk einschränken.
- Vor jeder Netzwerkänderung die tatsächliche Pterodactyl-/Wings-/Docker-Topologie sowie die
  Redis-Konnektivität aller bestehenden Clients prüfen; ein Compose-`external`-Netz allein
  beweist keine Isolation. `127.0.0.1` im Container ist dessen eigener Namespace und nicht
  automatisch der Host. Redis lauscht im Container auf allen Interfaces; Host-Port-Bindung,
  Firewall und Netzwerkteilnehmer sind entscheidend. Der Redis-Deploy ersetzt den Container,
  daher bleiben rein lokale Compose-Anpassungen nicht dauerhaft.
- Der Redis-Deploy akzeptiert optional getrennte GitHub-Secrets `AI_BRIDGE_REDIS_PASSWORD`,
  `AI_BOT_REDIS_PASSWORD` und `AI_STATUS_REDIS_PASSWORD`, rendert nur deren SHA-256-ACL-Hashes
  (64 kleingeschriebene Hex-Zeichen aus jeweils 32 zufälligen Bytes) und hält alle drei
  reservierten AI-Benutzer trotzdem deaktiviert. Das injiziert keine
  Umgebungsvariablen in Paper oder den privaten Bot. Runtime-Secret-Injection und tatsächliche
  Netzwerkparameter müssen erst nach dem Live-Topologie- und Protokoll-Audit eingerichtet werden.
- `PAPER_AI_BRIDGE_REDIS_HOST`, `PAPER_AI_BRIDGE_REDIS_PORT`,
  `PAPER_AI_BRIDGE_REDIS_USERNAME` und `PAPER_AI_BRIDGE_REDIS_PASSWORD` sind **vorgeschlagene
  Env-Namen**, keine bereits eingerichtete Injection. Das Paper-Service-Environment muss sie
  geschützt erhalten; der private Bot erhält eine eigene Redis-Identität und eigene Minecraft-
  Account-/Session-Secrets. Niemals Werte committen oder in Logs ausgeben. Siehe
  [SECRETS.md](../../SECRETS.md).

## Bot-Zugang und Schutz

1. **Versionen und Routing:** Im Repo sind weder ViaVersion-/ViaBackwards-Configs noch installierte
   JARs nachgewiesen; JARs sind kein verlässlicher Repo-Inventarstand. Auf den tatsächlich laufenden
   Instanzen kompatible Builds und Unterstützung der gesamten Kette **1.21.4 → Paper 26.2**
   prüfen und fehlende Übersetzungskomponenten installieren. ViaBackwards benötigt ViaVersion;
   Position und unterstützte Versionen anhand der tatsächlich eingesetzten Releases verifizieren.
   Velocity nutzt Online-Mode und schickt neue Verbindungen zunächst in die Lobby. Der Bot benötigt
   ein gültiges Konto und einen zulässigen Weg nach `survival`; kein globales Routing ändern.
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
   LuckPerms-Gruppe verwenden, kein OP, kein Wildcard- oder globales Schutz-Bypass-Recht.
   Baurechte explizit nur in der dafür freigegebenen Region/Claim bzw. dem Plot gewähren und
   Lands, WorldGuard und ggf. PlotSquared gemeinsam prüfen. Die Bridge-Grenzen schützen allein
   **nicht** gegen Bauaktionen des Spielers außerhalb der Zone. Bei widersprüchlichen oder
   fehlenden Schutzdaten nichts bauen; Grenzen und Claims auch serverseitig durchsetzen.
5. **Last & Threading:** Die vorgeschlagenen `min-tps: 18.0` und höchstens ein Snapshot pro Sekunde
   sind noch nicht implementiert. Chunk-/Schutz-APIs nur nach Paper-/Plugin-Threading-Vertrag
   abfragen; sichere Snapshots serverseitig erstellen und nur deren Verarbeitung/Redis-I/O
   asynchron ausführen. Größe, Frequenz und Warteschlangen begrenzen; bei niedriger TPS,
   Fehlern oder Redis-Ausfall pausieren, nicht unkontrolliert erneut versuchen. Paper konfiguriert
   ein allgemeines Packet-Limit von 500 pro 7 Sekunden mit Kick; `place_recipe` ist gesondert
   begrenzt. Ein eigenes BlockPlace-Limit war in den geprüften Paper-Configs nicht erkennbar.
   Bau- und Paketfrequenz konservativ halten und live beobachten, keine pauschalen Bypässe vergeben.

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

## Migration und Integrations-Gate

1. Vor dem Anschluss Docker-Netze, Pterodactyl/Wings-Routen, Host-Firewall und alle bestehenden
   LuckPerms-/HuskSync-Clients live inventarisieren. Dieses Repo enthält keinen Live-Zugang und
   keine Compose-Datei des privaten AI-Stacks.
2. Den realen Bridge-Quellcode/Protokollvertrag vom privaten Plugin-Owner beziehen: exakte
   Request-/Response-Keys, Pub/Sub-Kanäle (falls verwendet), Redis-Befehle, TTLs und Fehlerpfade.
   Daraus separate minimale ACLs je Bridge/Bot/Exporter ableiten. Keine `+@all`, Admin-Befehle,
   Fremd-Key-Muster oder unnötigen Kanäle erlauben.
3. Die isolierten ACL-Tests unter `infra/redis/tests/` ausführen und um erlaubte RPC-/Snapshot-
   sowie verbotene Fremd-Key-/Admin-/Kanal-Fälle für genau diesen Vertrag ergänzen. Zuerst gegen
   einen Test-Redis und ein nicht-produktives privates Netzwerk testen.
4. Credentials ausschließlich als getrennte GitHub-/Laufzeit-Secrets bereitstellen und im
   Deployment niemals ausgeben. Die bestehende Pipeline injiziert bislang nur ACL-Hashes auf
   Redis; Paper-/Bot-Prozess-Environment ist noch nicht angebunden. Der private Stack darf nicht
   mit LuckPerms-Zugangsdaten konfiguriert werden.
5. Für Migration Wartungsfenster wählen: Redis wird vom Workflow neu erstellt, daher kurzzeitige
   Reconnects für bestehende Clients einkalkulieren. Danach Legacy-PING, LuckPerms-Messaging und
   HuskSync-Wechsel prüfen, erst dann AI-Clients starten.
6. Rollback: AI-Clients stoppen, `ai_network` beim Redis-Deploy leer lassen und bei einer später
   aktivierten ACL die letzte bekannte Legacy-kompatible ACL wiederherstellen. Keine Keys löschen,
   kein `FLUSH*`; Redis-Host-Port und persistentes `redis-data` bleiben erhalten.
7. Rotation: getrennte AI-Secrets gemeinsam aktualisieren und den Redis-Deploy mit bestätigtem
   Netzwerknamen ausführen; Hashes bleiben in der geschützten Redis-Konfiguration, Werte nicht in
   Logs. Anschließend die jeweiligen Paper-/Bot-Runtime-Secrets aktualisieren und neu laden.
   Solange die Benutzer `off` sind, ist eine Rotation kein Freigabe- oder Aktivierungsschritt.

**Integrations-Gate:** Kein Live-Zugang zur tatsächlichen Pterodactyl-/Compose-Topologie und kein
Bridge-Protokoll liegt in diesem öffentlichen Repo vor. Die AI-ACLs bleiben daher fail-closed;
Produktivaktivierung wurde weder vorgenommen noch ausgelöst.

## Referenzen

[README (Wissensbasis)](README.md) · [LuckPerms](LuckPerms.md) · [CMI](CMI.md) ·
[Lands](Lands.md) · [WorldGuard](WorldGuard.md) ·
[Redis-Betrieb](../../infra/redis/README.md) · [Architektur](../ARCHITECTURE.md)
