# WorldGuard (+ WorldEdit)

**Regionsschutz · lobby / survival / rpg(mining) · lokal (pro Welt)**

## Zweck
WorldGuard schützt Regionen und steuert Flags (PvP, Bau, Mob-Spawn, Greeting, …). WorldEdit ist die
zugrunde liegende Bearbeitungs-/Selektions-Engine (als Abhängigkeit gebündelt).

## Wo (Server & Config-Pfade)
Vorhanden auf **lobby, survival, rpg(mining)** (nicht auf skyblock – dort übernimmt SuperiorSkyblock2
den Inselschutz). `<server>/plugins/WorldGuard/`
- `config.yml` – globale Optionen
- `worlds/<welt>/regions.yml` – **Regionsdefinitionen je Welt** (Laufzeitdaten, i. d. R. nicht deployt)

## Storage & Secrets
Lokal, keine DB, keine Secrets. Regionsdaten liegen pro Welt unter `worlds/`.

## Wichtige Einstellungen / typische Aufgaben
- **Globale Flags/Defaults** → `config.yml` (z. B. Bau/PvP-Standards).
- **Region/Flag** in-game: `/rg flag <region> <flag> <wert>` (Regionsdaten werden serverseitig gespeichert).
- Lobby: Schutz gegen Bau/Interaktion im Hub; Survival/RPG: Spawn-Schutz, PvP-Zonen.

## Survival: KI-Zone `festas-ai-city` (Issue #164)

**Runbook, nicht bereits eingerichtet.** Ziel: `world`, inkl. X/Z -256 bis 255 und Y -64 bis
319; Member `a5261064-fa26-49b7-8059-e483c6378c23`. Die Live-Regionsdaten sind nicht im Repo
beurteilbar. Keine `regions.yml` erstellen, deployen, ersetzen oder direkt bearbeiten.

### Vorbedingungen – bei Konflikten stoppen

1. Auf dem **Survival-Backend** mit ausreichenden Rechten in Welt `world` arbeiten. Einen aktuellen,
   konsistenten Backup-Snapshot der Live-WorldGuard-Regionsdaten und der Lands-Daten durch den
   Betreiber sicherstellen; keinen Snapshot zurückspielen. Welt-Höhengrenzen und installierte
   WorldGuard-/FAWE-Version sowie verfügbare Flags prüfen.
2. Mit `//sel cuboid`, `//pos1 -256,-64,-256`, `//pos2 255,319,255` die Auswahl setzen und mit
   `//size` prüfen: **512 × 384 × 512**, inklusive beider Eckpunkte. Auswahlbefehle ändern keine Blöcke.
   `/rg info -w world festas-ai-city` muss bestätigen, dass die ID noch nicht existiert; bei
   vorhandener ID oder unklarem Fehler stoppen, nicht `redefine` verwenden.
3. `/rg list -w world -s` vollständig durchblättern und alle schneidenden Regionen mit
   `/rg info -w world <id>` und `/rg flags -w world <id>` prüfen, ebenso `__global__`. Lands-Claims
   im gesamten Gebiet und an seinen Grenzen separat live prüfen. Bei Überschneidungen oder
   ungeklärten Auswirkungen auf vorhandene Schutzregeln/Claims **nicht fortfahren**: eine neue
   Region kann bestehende Nutzungsrechte auch ohne Änderung der alten Regionen verändern.
4. **Blocker:** Upstream-WorldGuard hat kein eingebautes `mob-griefing`-Regionsflag. Ein etwaiges
   zusätzlich registriertes Flag und dessen tatsächliche Abdeckung wären versions- und pluginabhängig
   zu prüfen. Der weltweite Gamerule `mobGriefing` ist kein regionslokaler Ersatz und darf dafür nicht
   geändert werden. Separate, verifizierte Lösung absprechen.
5. **Blocker:** Im Repo steht `regions.high-frequency-flags: false`; `fire-spread` benötigt laut
   WorldGuard diese Option. Live-Konfiguration einschließlich Welt-Overrides prüfen. Nicht eigenmächtig
   global aktivieren: Auswirkungen auf andere Regionen und Performance zuerst freigeben, Änderung
   separat planen und Wirkung testen.

### Einrichtung nach Freigabe und Klärung aller Blocker

In-Game auf Survival in `world`; Auswahl aus Schritt 2 unmittelbar vorher erneut prüfen. Befehle
einzeln ausführen und bei jedem Fehler stoppen:

```text
/rg define -w world festas-ai-city
/rg addmember -w world festas-ai-city a5261064-fa26-49b7-8059-e483c6378c23
/rg flag festas-ai-city build -w world -g nonmembers deny
/rg flag festas-ai-city pvp -w world deny
/rg flag festas-ai-city creeper-explosion -w world deny
/rg flag festas-ai-city tnt -w world deny
/rg flag festas-ai-city fire-spread -w world deny
```

`nonmembers` ist eine WorldGuard-Regionsgruppe, keine LuckPerms-Gruppe; Owner gelten ebenfalls
als Member. `build deny` ohne `-g nonmembers` würde auch Member betreffen. Die neue Region hat
standardmäßig Priorität 0; keine Priorität oder Elternregion pauschal setzen. Explizites `build`
kann Wechselwirkungen mit anderen Schutzflags haben; insbesondere können `block-break` und
`block-place` es übersteuern. `entry` bleibt bewusst ungesetzt: Der WorldGuard-Standard erlaubt
Eintritt, ein `entry deny` einer anderen Region kann dennoch wirken. Nicht blind `entry allow` setzen
und damit einen bestehenden Schutz übersteuern.

### Prüfung und Grenzen

- `/rg info -u -w world festas-ai-city` und `/rg flags -w world festas-ai-city`: Grenzen,
  UUID-Membership, Gruppe und Flags prüfen. Änderungen werden automatisch gespeichert; bei Bedarf
  `/rg save -w world` und Abschluss abwarten. Kein `/rg load`: dabei droht Verlust neuer Änderungen.
- Mit echten, nicht-OP Testkonten **ohne wirksamen Bypass** innerhalb und knapp außerhalb aller
  Grenzen testen: Member kann platzieren/abbauen, Nonmember nicht; beide können eintreten; PvP,
  Creeper, TNT und Feuerausbreitung sind wie gewünscht gesperrt. Tests kontrolliert und ohne
  Gefährdung bestehender Bauten durchführen; zusätzlich vorhandene Schutz- und Lands-Regeln testen.
- WorldGuard dokumentiert `worldguard.region.bypass.<world>` für Regionsschutz, mit Ausnahme von
  PvP-deny; OP/Wildcards können Bypass verleihen. Das beweist keinen Bypass für eine konkrete KI:
  reale Identität, effektive Rechte und Aktionen des Bridge-/Fake-Players separat prüfen. Im Repo
  steht zudem `regions.fake-player-build-override: true`; Live-Wirkung und Lands-/FAWE-Schutz
  experimentell prüfen, nicht annehmen, dass Membership oder Bypass alle Plugins übersteuert.
- Schutz vor **sämtlichem** Mob-Griefing ist durch die obigen Befehle nicht nachgewiesen. Erst nach
  separater Lösung und vollständigem Live-Test als erfüllt melden.

Quellen: [WorldGuard Regionsbefehle](https://worldguard.enginehub.org/en/latest/regions/commands/),
[Flags](https://worldguard.enginehub.org/en/latest/regions/flags/),
[Prioritäten](https://worldguard.enginehub.org/en/latest/regions/priorities/),
[Permissions](https://worldguard.enginehub.org/en/latest/permissions/),
[WorldEdit-Auswahl](https://worldedit.enginehub.org/en/latest/usage/regions/selections/) und
[WorldGuard UUID-Auflösung](https://github.com/EngineHub/WorldGuard/blob/master/worldguard-core/src/main/java/com/sk89q/worldguard/protection/util/DomainInputResolver.java).

## Cross-Server / Gotchas
- **Skyblock nutzt WorldGuard nicht** – Inselrechte laufen über SuperiorSkyblock2-Rollen.
- Regionen sind welt-/servergebunden; nicht netzwerkweit. `worlds/`-Regionsdaten sind meist Serverstand
  und nicht im Repo gepflegt – Änderungen bevorzugt über `config.yml` bzw. dokumentierte Befehle.

## Custom Agent
[`.github/agents/worldguard.agent.md`](../../.github/agents/worldguard.agent.md)

## Referenzen
[README (Wissensbasis)](README.md) · [Multiverse.md](Multiverse.md) · [SuperiorSkyblock2.md](SuperiorSkyblock2.md)
