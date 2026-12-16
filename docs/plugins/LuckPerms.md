# LuckPerms

**Permissions & Ränge · lobby / survival / skyblock / rpg(mining) · MariaDB (netzwerkweit geteilt)**

## Zweck
LuckPerms verwaltet alle Permissions, Gruppen, Tracks und Meta-Werte (Prefix/Suffix, Weight) –
**netzwerkweit** über eine geteilte Datenbank. Live-Änderungen werden per Redis-Messaging an alle
Server gepusht.

## Wo (Server & Config-Pfade)
Gleiche Struktur auf jedem Backend: `<server>/plugins/LuckPerms/`
- `config.yml` – Storage, Messaging, Kontext-Optionen (die zentrale Datei)
- `contexts.json` – server-/weltbezogene Kontexte
- `translations/` – Sprachdateien

Die **Rang-/Gruppendaten selbst liegen in der DB** (`s4_perms`), nicht als Datei im Repo. Der
Web-Editor (`/lp editor`) ist der bevorzugte Weg, Gruppen/Nodes zu ändern.

## Storage & Secrets
- `storage-method: MariaDB`, Datenbank **`s4_perms`**, geteilt von Proxy + allen Backends.
- Platzhalter in `config.yml`: `__LUCKPERMS_DB_ADDRESS__`, `__LUCKPERMS_DB_DATABASE__`,
  `__LUCKPERMS_DB_USER__`, `__LUCKPERMS_DB_PASSWORD__` (injiziert aus `LUCKPERMS_DB_ENV`).
- Redis-Messaging-Passwort: `__REDIS_PASSWORD__` (aus `REDIS_PASSWORD`).
- Read-only-Website-Zugriff (Rang für Bestenliste) läuft über einen **separaten** SELECT-User
  (`LUCKPERMS_RO_DB_ENV`), nicht den RW-User.

## Wichtige Einstellungen / typische Aufgaben
- **Pool-Größe** ist bewusst fest (10 Verbindungen), da alle Server gleichzeitig zugreifen.
- **Messaging-Service** (`redis`) muss aktiv sein, damit Rang-Änderungen sofort netzwerkweit gelten.
- Rang setzen: `/lp user <player> group set <group>` bzw. Track: `/lp user <player> promote <track>`.
- Kontext-basierte Rechte (pro Server/Welt) → `contexts.json` + `config.yml`.

## Geplante Architect-Berechtigung (Survival)

Der Schreibpfad von FestasAIArchitect ist noch **nicht implementiert**; Upstream
[#38](https://github.com/Festas/FestasAIArchitect/pull/38) ist weiterhin ein Draft. Die
Berechtigung `festas.architect.admin` und die geplanten Befehle
`/architect pause|resume|status|undo <jobId>` sind daher nur vorgemerkt und derzeit nicht nutzbar.
Erst nach Merge/Implementierung und Prüfung des tatsächlich installierten Builds Änderungen an der
LuckPerms-Datenbank erwägen.

Wenn der Schreibpfad freigegeben wird, soll der Node ausschließlich bestehenden, live bestätigten
Admin-/Owner-Gruppen erteilt werden und möglichst auf `server=survival` begrenzt sein. Beispiel für
eine **erst nach Verifikation auszuführende** Gruppenänderung:

```text
/lp group <live-verifizierte-admin-oder-owner-gruppe> permission set festas.architect.admin true server=survival
```

Die LuckPerms-Datenbank `s4_perms` ist geteilt: Ein solcher Eintrag wird dort netzwerkweit
gespeichert; der Kontext `server=survival` begrenzt, wo er gilt. Keine Änderung an `config.yml`
vornehmen und keinen kontextlosen/globalen Grant setzen.

**Gruppennamen nicht erraten:** Die Repo-Datei
`survival/plugins/Skript/scripts/ranks_setup.sk` führt bei ihrem Setup Gruppen wie `security`,
`manager`, `vorstand` und `inhaber` auf; sie beweist weder, dass diese aktuell in der Live-DB
vorhanden sind, noch welche davon Admin-/Owner-Zugriff haben. `adminvater` erscheint dort unter
Donator-Rängen und darf nicht allein wegen seines Namens als Admin-Gruppe gelten. Vor jeder
Änderung die aktuellen Gruppen und ihre Rolle mit dem Betreiber anhand der Live-DB bestätigen
(z. B. `/lp listgroups` und Gruppeninformationen/Vererbung im LuckPerms-Web-Editor).

**Vor und nach einem Grant effektiv prüfen:** Für die bestätigten Zielgruppen und Testkonten den
direkten Node, Eltern-/Vererbungsgruppen und deren Nodes prüfen. Insbesondere direkte und geerbte
`*`, `festas.*`, `festas.architect.*` sowie `festas.architect.admin` einschließlich Kontexten
ausschließen bzw. bewerten; danach die effektive Berechtigung im Kontext `server=survival` mit
LuckPerms prüfen. Auch Operator-/OP-Status separat kontrollieren, da er Berechtigungsprüfungen
umgehen kann. Keine Wildcards oder OP-Rechte als Ersatz vergeben.

Für den Bot können die Standardgruppe oder eine dedizierte minimal berechtigte Gruppe bestehen
bleiben bzw. genutzt werden; notwendige Minimalgruppen sind nicht pauschal auszuschließen. Dem Bot
keine Admin-/Bypass-Rechte und insbesondere nicht `festas.architect.admin` erteilen – auch nicht
vorübergehend.

## Cross-Server / Gotchas
- **Eine geteilte DB** → Änderungen gelten überall. `config.yml` je Server nur bei server-spezifischen
  Kontexten unterschiedlich; DB-Zugang identisch (Platzhalter).
- Fällt die DB-Auth aus, brechen Permissions/Plan gleichzeitig (gleiche MariaDB-Instanz) – siehe
  Logs in `server-logs/`.
- CMI-Zeitrang, Rankup und Autorank promoten Spieler über **LuckPerms-Gruppen** – Gruppennamen
  konsistent halten.

## Custom Agent
[`.github/agents/luckperms.agent.md`](../../.github/agents/luckperms.agent.md)

## Referenzen
[README (Wissensbasis)](README.md) · [CMI.md](CMI.md) · [Rankup.md](Rankup.md) ·
[`docs/infrastructure/DATENBANKEN.md`](../infrastructure/DATENBANKEN.md)
