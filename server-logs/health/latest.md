# 🩺 Festas Server – Wartungs- & Health-Bericht

_Automatisch erzeugt von `tools/server-maintenance/festas-maintenance.sh`._

**Gesamtstatus:** 🔴 **KRITISCH** · erstellt 2026-12-16 02:03:15 UTC · Host `festas-builds`

| Kennzahl | Wert |
|---|---|
| Festplatte `/` | 37 % belegt |
| RAM | 80 % belegt |
| Paket-Updates offen | 1 |
| Fehlgeschlagene Dienste | 0 |
| Modus dieses Laufs | `full` |
| Trend | Seit letztem Lauf: +1.5GB auf `/`. |

**Wichtigste Befunde:**

- 🔴 In 7 Tagen 9 OOM-Killer-Ereignisse – RAM/Limits prüfen.
- 🟡 Container in Restart-/Fehler-Zustand – Logs prüfen.
- 🟡 RAM-Auslastung 80 % (Schwelle 80 %).
- 🟡 Interner Dienst 'Plan Analytics' (Port 8804) ist laut Host-Status öffentlich freigegeben – dokumentiert ist nur Reverse-Proxy/Loopback.
- 🟡 Interner Dienst 'BlueMap Survival' (Port 8102) bindet auf allen Interfaces – dokumentiert ist nur Reverse-Proxy/Loopback.
- 🟡 Viele fehlgeschlagene Logins (9881) – Brute-Force? fail2ban prüfen.
- 🟡 1 sicherheitsrelevante Updates ausstehend.

**Empfehlungen (Optimierungspotenzial):**

- Alte Kernel/Pakete entfernen (`apt-get -y autoremove --purge`).
- Port 8804 (Plan Analytics) in UFW schließen oder nur nach `127.0.0.1` veröffentlichen.
- Port 8102 (BlueMap Survival) nur nach `127.0.0.1` veröffentlichen; falls bewusst breiter gebunden, Host-Firewall/UFW explizit prüfen.
- Paket-Updates einspielen (Modus `maintain`/`full`).


## 🖥️ System-Übersicht

| Feld | Wert |
|---|---|
| Host | `festas-builds` |
| OS | Ubuntu 24.04.5 LTS |
| Kernel | Linux 6.8.0-155-generic |
| Virtualisierung | kvm |
| CPU-Kerne | 8 |
| Load (1/5/15) | 0.18, 0.22, 0.22 |
| Uptime | up 16 hours, 3 minutes |

## 💾 Speicherplatz


### Dateisysteme (df)

```
Filesystem     Type     Size  Used Avail Use% Mounted on
/dev/sda1      ext4     301G  106G  182G  37% /
/dev/sda15     vfat     253M  146K  252M   1% /boot/efi
overlay        overlay  301G  106G  182G  37% /var/lib/docker/rootfs/overlayfs/cef7a6697e1ba171f98222fc5da596017c4c485afea45a89027f536e185820c7
overlay        overlay  301G  106G  182G  37% /var/lib/docker/rootfs/overlayfs/771e0c9552f3dbab7f47f8346da6b40a01dd19b17396f27cfd440dc97b3cf08b
overlay        overlay  301G  106G  182G  37% /var/lib/docker/rootfs/overlayfs/8bc34fa36ea89c3c48b356664294fa89e9dff02d6da84231354276e6e1ee783b
overlay        overlay  301G  106G  182G  37% /var/lib/docker/rootfs/overlayfs/898ac8616e791630baf80873a13bc758ddbf59a599a69efaa18e3fb51140aff5
overlay        overlay  301G  106G  182G  37% /var/lib/docker/rootfs/overlayfs/86bafecd0a19af1cacf4a2269ee55a93d3d7141022c4da53519f9ee7bf7a6fd9
overlay        overlay  301G  106G  182G  37% /var/lib/docker/rootfs/overlayfs/c0309592ed9bad4dcbb8be821a30974b7efcc92cd4dd45aeb2b44e867b4f0247
overlay        overlay  301G  106G  182G  37% /var/lib/docker/rootfs/overlayfs/511608cedba404a04f0944da367c5b7c8cc0426c4fd7deebd4cce1a2d6a6932b
```
**Root (`/`):** 106GB / 301GB belegt (37 %), frei: 182GB.
**Inodes (`/`):** 6 % belegt.

### Größte Verzeichnisse unter / (eine Ebene)

```
```

### Größte Verzeichnisse (Top 20)

```
```

### Größte Einzeldateien (Top 20)

```
```

### Bekannte Speicherfresser

| Bereich | Pfad | Größe |
|---|---|---|
| Docker gesamt | `/var/lib/docker` | 0B |
| Pterodactyl-Volumes | `/var/lib/pterodactyl/volumes` | 0B |
| System-Logs | `/var/log` | 0B |
| Journald | `/var/log/journal` | 0B |
| APT-Cache | `/var/cache/apt` | 0B |
| Snap | `/var/lib/snapd` | 0B |
| Tmp | `/tmp` | 0B |
| Home | `/home` | 0B |

**Alte Kernel installiert:** 1 (aktiv: `6.8.0-155-generic`) → `apt-get autoremove` gibt Platz frei.

## 🐳 Docker & Container


### Speicherverbrauch (docker system df)

```
TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          6         6         2.619GB   0B (0%)
Containers      10        7         237.6kB   12.29kB (5%)
Local Volumes   7         0         2.863GB   2.863GB (100%)
Build Cache     9         0         310.6MB   0B
```

Wiedergewinnbar laut Docker: **0B (0%)**.

### Container-Status

```
NAMES                                  STATUS                      SIZE
festas-redis                           Up 2 hours (healthy)        24.6kB (virtual 41.6MB)
b50e2f8c-440f-4910-8f00-29577afbc455   Up 10 hours                 4.1kB (virtual 614MB)
cfb531d8-3843-4bff-a8d5-b534aa58fc92   Up 11 hours                 4.1kB (virtual 614MB)
39a0762a-9e53-4b5b-8810-2bf63410800d   Up 11 hours                 4.1kB (virtual 614MB)
8f7bfcb0-17ec-465f-93c2-86a29695bfa6   Created                     4.1kB (virtual 905MB)
0af91553-d5ef-42fc-9ed1-97daaf3c4d70   Exited (137) 15 hours ago   4.1kB (virtual 614MB)
80c1457a-55b2-4671-82a8-60063041558b   Exited (0) 15 hours ago     4.1kB (virtual 614MB)
cosmic-survivor                        Up 16 hours (healthy)       81.9kB (virtual 53.1MB)
minecraft-web                          Up 16 hours (healthy)       81.9kB (virtual 68.5MB)
fire-simulator                         Up 16 hours                 24.6kB (virtual 233MB)
```

Container: **7/10** laufend, **0** ungesund.

**Auffällige Container (Restarting/Exited≠0):**
```
0af91553-d5ef-42fc-9ed1-97daaf3c4d70 Exited (137) 15 hours ago
```

## 🪶 Pterodactyl / Wings

Wings-Dienst: **aktiv**.

### Server-Volumes (größte 15)

```
```

## ⛏️ Minecraft-Server (Welten & Logs)

| Server | Root | Welten | Logs | Plugins |
|---|---|---|---|---|
| Lobby | `/var/lib/pterodactyl/volumes/39a0762a-9e53-4b5b-8810-2bf63410800d` | 0B | 0B | 0B |
| Proxy | `/var/lib/pterodactyl/volumes/b50e2f8c-440f-4910-8f00-29577afbc455` | 0B | 0B | 0B |
| Survival | `/var/lib/pterodactyl/volumes/cfb531d8-3843-4bff-a8d5-b534aa58fc92` | 0B | 0B | 0B |
| Skyblock | `/var/lib/pterodactyl/volumes/80c1457a-55b2-4671-82a8-60063041558b` | 0B | 0B | 0B |
| Mining(rpg) | `/var/lib/pterodactyl/volumes/0af91553-d5ef-42fc-9ed1-97daaf3c4d70` | 0B | 0B | 0B |

## 🧠 Arbeitsspeicher & Prozesse


### Speicher (free)

```
               total        used        free      shared  buff/cache   available
Mem:            15Gi        12Gi       284Mi        55Mi       3.1Gi       3.0Gi
Swap:          2.0Gi        14Mi       2.0Gi
```

**RAM-Auslastung:** 80 % belegt.
**Swap:** 0 % belegt.

### Top 15 Prozesse nach RAM (RSS)

```
    PID    PPID USER       RSS %MEM %CPU COMMAND
  70836   70809 pteroda+ 8326416 52.0 6.0 java
  70370   70345 pteroda+ 2264460 14.1 3.9 java
  72042   72017 pteroda+ 691056  4.3 4.0 java
   1169       1 mysql    425168  2.6 0.4 mariadbd
   1193       1 root     83512  0.5  0.7 dockerd
  11479       1 www-data 75336  0.4  0.0 php
   1762    1668 fire     68616  0.4  0.0 next-server (v
  68761   68748 www-data 59792  0.3  0.0 php-fpm8.3
  71501   68748 www-data 59228  0.3  0.0 php-fpm8.3
  70110   68748 www-data 58288  0.3  0.0 php-fpm8.3
   1015       1 root     48252  0.3  0.6 containerd
  33939       1 root     47972  0.3  0.0 fail2ban-server
   7748       1 root     44836  0.2  0.0 snapd
    398       1 root     41228  0.2  0.0 systemd-journal
  68748       1 root     37660  0.2  0.0 php-fpm8.3
```

### Top 10 Prozesse nach CPU

```
    PID USER     %CPU %MEM COMMAND
  70836 pteroda+  6.0 52.0 java
  67336 root      4.3  0.2 wings
  72042 pteroda+  4.0  4.3 java
  70370 pteroda+  3.9 14.1 java
 172830 root      1.9  0.0 bash
   1193 root      0.7  0.5 dockerd
 156670 pteroda+  0.6  0.0 redis-server
   1015 root      0.6  0.3 containerd
   1169 mysql     0.4  2.6 mariadbd
 172750 root      0.3  0.0 sshd
```

**OOM-Ereignisse (7 Tage):** 9.

## 🩺 Dienste & Health


### Fehlgeschlagene Units

Keine fehlgeschlagenen Units. ✅

### Kern-Dienste

| Dienst | Status |
|---|---|
| docker | active |
| wings | active |
| nginx | active |
| mariadb | active |
| mysql | active |
| redis-server | active |
| redis | active |
| fail2ban | active |
| ssh | active |
| cron | active |
| systemd-timesyncd | active |

**Zeit-Synchronisation (NTP):** yes.

## 🌐 Netzwerk


### Offene Ports (LISTEN)

```
tcp 0.0.0.0:19132
tcp 0.0.0.0:22
tcp 0.0.0.0:25565
tcp 0.0.0.0:25600
tcp 0.0.0.0:3306
tcp 0.0.0.0:443
tcp 0.0.0.0:6379
tcp 0.0.0.0:80
tcp 0.0.0.0:8100
tcp 0.0.0.0:8102
tcp 0.0.0.0:8804
tcp 127.0.0.1:3200
tcp 127.0.0.1:5432
tcp 127.0.0.1:8200
tcp 127.0.0.1:8201
tcp 127.0.0.53%lo:53
tcp 127.0.0.54:53
tcp [::1]:5432
tcp [::1]:6379
tcp 172.18.0.1:25566
tcp 172.18.0.1:25568
tcp 172.18.0.1:6380
tcp *:2022
tcp [::]:22
tcp [::]:443
tcp [::]:80
tcp *:8080
udp 0.0.0.0:19132
udp 0.0.0.0:25565
udp 0.0.0.0:25600
udp 0.0.0.0:8100
udp 0.0.0.0:8102
udp 0.0.0.0:8804
udp 127.0.0.53%lo:53
udp 127.0.0.54:53
udp 128.140.99.121%eth0:68
udp 172.18.0.1:25566
udp 172.18.0.1:25568
```

**Etablierte Verbindungen:** 53.

### Konnektivität & DNS

Öffentliche IPv4: `128.140.99.121` · DNS-Auflösung: ja.

## 🔐 Sicherheit


### Firewall

```
Status: active

To                         Action      From
--                         ------      ----
Anywhere on pterodactyl0   ALLOW       Anywhere                  
25565/tcp                  ALLOW       Anywhere                   # Velocity Proxy
22/tcp                     ALLOW       Anywhere                  
80/tcp                     ALLOW       Anywhere                  
443/tcp                    ALLOW       Anywhere                  
8080/tcp                   ALLOW       Anywhere                  
19132/udp                  ALLOW       Anywhere                   # GeyserMC Bedrock
8100/tcp                   ALLOW       Anywhere                   # Bluemap Webinterface
2022/tcp                   ALLOW       Anywhere                  
8101                       ALLOW       Anywhere                  
3306/tcp                   ALLOW       172.25.0.0/16             
6379/tcp                   ALLOW       172.25.0.0/16             
25599/tcp                  ALLOW       Anywhere                  
25600/tcp                  ALLOW       Anywhere                  
27015/udp                  ALLOW       Anywhere                  
27016/udp                  ALLOW       Anywhere                  
8085/tcp                   ALLOW       Anywhere                  
8804/tcp                   ALLOW       Anywhere                   # Plan Analytics
Anywhere (v6) on pterodactyl0 ALLOW       Anywhere (v6)             
25565/tcp (v6)             ALLOW       Anywhere (v6)              # Velocity Proxy
22/tcp (v6)                ALLOW       Anywhere (v6)             
80/tcp (v6)                ALLOW       Anywhere (v6)             
443/tcp (v6)               ALLOW       Anywhere (v6)             
8080/tcp (v6)              ALLOW       Anywhere (v6)             
19132/udp (v6)             ALLOW       Anywhere (v6)              # GeyserMC Bedrock
8100/tcp (v6)              ALLOW       Anywhere (v6)              # Bluemap Webinterface
2022/tcp (v6)              ALLOW       Anywhere (v6)             
8101 (v6)                  ALLOW       Anywhere (v6)             
25599/tcp (v6)             ALLOW       Anywhere (v6)             
25600/tcp (v6)             ALLOW       Anywhere (v6)             
27015/udp (v6)             ALLOW       Anywhere (v6)             
27016/udp (v6)             ALLOW       Anywhere (v6)             
8085/tcp (v6)              ALLOW       Anywhere (v6)             
8804/tcp (v6)              ALLOW       Anywhere (v6)              # Plan Analytics

```

### Interne Reverse-Proxy-Dienste

Heuristik auf Basis von `docs/infrastructure/PLAN.md` und
`docs/infrastructure/BLUEMAP.md`: diese Ports sind dokumentiert als
**intern-only** und sollen hostseitig nur via Loopback erreichbar sein.
Gewarnt wird bei Bind-Mismatches – also Nicht-Loopback-Binds oder nur `[::1]` trotz nginx-Upstream `127.0.0.1`.
Bestätigte UFW-`ALLOW Anywhere`-Freigaben werden zusätzlich explizit als öffentlich markiert.

| Dienst | Port | Soll | Beobachtung |
|---|---:|---|---|
| Plan Analytics | `8804` | nur via nginx / Host-Loopback | ⚠️ öffentlich freigegeben (0.0.0.0:8804, 0.0.0.0:8804; UFW `ALLOW Anywhere`) |
| BlueMap Survival | `8102` | nur via nginx / Host-Loopback | ⚠️ bindet auf allen Interfaces (0.0.0.0:8102, 0.0.0.0:8102); intern-only-Vorgabe verletzt, öffentliche Freigabe per UFW nicht bestätigt |
| BlueMap Mining | `8103` | nur via nginx / Host-Loopback | _kein Listener erkannt_ |

### fail2ban

```
Status
|- Number of jail:	1
`- Jail list:	sshd
```

### Fehlgeschlagene Logins (7 Tage)

Fehlgeschlagene Passwort-Logins: **9881**.

### Letzte Anmeldungen

```
root     pts/1        94.219.62.18     Tue Dec 15 23:36   still logged in
root     pts/0        213.244.62.130   Tue Dec 15 23:22 - 01:46  (02:23)
root     pts/0        213.244.62.130   Tue Dec 15 15:54 - 17:35  (01:40)
root     pts/0        213.244.62.130   Tue Dec 15 15:51 - 15:54  (00:03)
root     pts/0        213.244.62.130   Tue Dec 15 15:49 - 15:51  (00:01)
```

## 📦 Paket-Updates

Verfügbare Updates: **1** (davon sicherheitsrelevant: **1**).

### Aktualisierbare Pakete (Auszug)

```
Inst sudo [1.9.15p5-3ubuntu5.24.04.4] (1.9.15p5-3ubuntu5.24.04.5 Ubuntu:24.04/noble-security [amd64])
```

## 📜 Log-Analyse (7 Tage)

Journald: **15064** Fehler, **62016** Warnungen (7 Tage).

### Häufigste Fehlermeldungen

```
  11279 systemd[#]: Failed to start plan-players-export.service - Export Plan player counts into players.json for the website.
   1821 systemd[#]: Failed to start leaderboard-export.service - Export the player leaderboard (playtime + LuckPerms rank) into leaderboard.json.
   1821 systemd[#]: Failed to start economy-export.service - Export the per-server richest-players board (CMI balance + LuckPerms rank) into economy.json.
    113 sshd[#]: error: kex_exchange_identification: read: Connection reset by peer
      8 sshd[#]: fatal: userauth_finish: send failure packet: Broken pipe [preauth]
      7 sshd[#]: fatal: userauth_finish: send failure packet: Connection reset by peer [preauth]
      7 sshd[#]: error: Protocol major versions differ: # vs. #
      3 kernel: Memory cgroup out of memory: Killed process # (java) total-vm:#kB, anon-rss:#kB, file-rss:#kB, shmem-rss:#kB, UID:# pgtables:#kB oom_score_adj:#
      2 sshd[#]: fatal: userauth_pubkey: parse publickey packet: incomplete message [preauth]
      2 sshd[#]: error: kex_protocol_error: type # seq # [preauth]
```

Kernel-I/O-/Dateisystem-Fehler (7 Tage): **0**.

## 🌡️ Datenträger-Gesundheit & Sensoren

_smartctl (smartmontools) nicht installiert – SMART-Check übersprungen._

## 🔏 TLS-Zertifikate

- `mc.festas-builds.com`: gültig bis Jan 16 15:43:58 2027 GMT (**31 Tage**).

## 🗄️ Backups (Heuristik)

- `/var/backups` (0B); neueste Datei: 2026-12-16+00:00:01.9728631410 /var/backups/alternatives.tar.0

> Aufbewahrung/Off-Site siehe [docs/infrastructure/BACKUPS.md](../../docs/infrastructure/BACKUPS.md).

## 🧹 Aufräum-Kandidaten

Diese Posten lassen sich typischerweise gefahrlos freigeben. Im Modus
`maintain`/`full` erledigt der Agent die mit **(auto)** markierten Punkte.

| Kandidat | Umfang | Aktion |
|---|---|---|
| APT-Paketcache | 0B | `apt-get clean` **(auto)** |
| Journald-Logs | aktuell ? | `journalctl --vacuum-time=14d` **(auto)** |
| Docker (dangling/build-cache) | 0B (0%) | `docker system prune -f` **(auto)** |
| Verwaiste Pakete/Kernel | variabel | `apt-get autoremove --purge` **(auto)** |
| Temp-Dateien | `/tmp` (0B) | `systemd-tmpfiles --clean` **(auto)** |

> **Nie automatisch gelöscht:** Welten, Spielerdaten, Datenbanken, Backups
> und Docker-**Volumes**. Diese werden nur analysiert.

## 🔧 Durchgeführte Wartungsaktionen


**Freigegebener Speicher in diesem Lauf:** 263MB.

**Protokoll:**
- Paket-Updates installiert (apt-get upgrade, all).
- Verwaiste Pakete/Kernel entfernt (autoremove --purge).
- APT-Paketcache geleert (clean).
- Journald eingedampft (time=14d, size=500M).
- Docker aufgeräumt (dangling Images, gestoppte Container, Build-Cache).
- Alte Temp-Dateien nach systemd-Policy bereinigt.

---

<sub>Erzeugt am 2026-12-16 02:03:15 UTC · Modus `full` ·
Details/Anpassung: [tools/server-maintenance/README.md](../../tools/server-maintenance/README.md)</sub>
