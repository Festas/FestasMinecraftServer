# 🩺 Festas Server – Wartungs- & Health-Bericht

_Automatisch erzeugt von `tools/server-maintenance/festas-maintenance.sh`._

**Gesamtstatus:** 🟡 **WARNUNG** · erstellt 2026-12-02 02:05:54 UTC · Host `festas-builds`

| Kennzahl | Wert |
|---|---|
| Festplatte `/` | 37 % belegt |
| RAM | 7 % belegt |
| Paket-Updates offen | 21 |
| Fehlgeschlagene Dienste | 4 |
| Modus dieses Laufs | `full` |
| Trend | Seit letztem Lauf: -740MB auf `/`. |

**Wichtigste Befunde:**

- 🟡 4 fehlgeschlagene systemd-Unit(s).
- 🟡 Viele fehlgeschlagene Logins (14864) – Brute-Force? fail2ban prüfen.
- 🟡 18 sicherheitsrelevante Updates ausstehend.

**Empfehlungen (Optimierungspotenzial):**

- Alte Kernel/Pakete entfernen (`apt-get -y autoremove --purge`).
- Fehlgeschlagene Dienste untersuchen (`systemctl --failed`).
- Paket-Updates einspielen (Modus `maintain`/`full`).
- Host-Reboot einplanen (Kernel/Bibliotheks-Updates aktivieren).


## 🖥️ System-Übersicht

| Feld | Wert |
|---|---|
| Host | `festas-builds` |
| OS | Ubuntu 24.04.5 LTS |
| Kernel | Linux 6.8.0-138-generic |
| Virtualisierung | kvm |
| CPU-Kerne | 8 |
| Load (1/5/15) | 0.00, 0.00, 0.00 |
| Uptime | up 14 weeks, 3 days, 13 hours, 54 minutes |

## 💾 Speicherplatz


### Dateisysteme (df)

```
Filesystem     Type     Size  Used Avail Use% Mounted on
/dev/sda1      ext4     301G  105G  184G  37% /
/dev/sda15     vfat     253M  146K  252M   1% /boot/efi
overlay        overlay  301G  105G  184G  37% /var/lib/docker/rootfs/overlayfs/771e0c9552f3dbab7f47f8346da6b40a01dd19b17396f27cfd440dc97b3cf08b
overlay        overlay  301G  105G  184G  37% /var/lib/docker/rootfs/overlayfs/be941dded444bd4725031331a62c51031e6db968ff912aba8bf37de8f96fad7c
overlay        overlay  301G  105G  184G  37% /var/lib/docker/rootfs/overlayfs/bfd613e2007d272beb2a8e1fb4a168746000f1cb438506596ae69ec24bb72430
overlay        overlay  301G  105G  184G  37% /var/lib/docker/rootfs/overlayfs/8bc34fa36ea89c3c48b356664294fa89e9dff02d6da84231354276e6e1ee783b
```
**Root (`/`):** 105GB / 301GB belegt (37 %), frei: 184GB.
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

**Alte Kernel installiert:** 1 (aktiv: `6.8.0-138-generic`) → `apt-get autoremove` gibt Platz frei.

## 🐳 Docker & Container


### Speicherverbrauch (docker system df)

```
TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          5         4         1.36GB    822.2MB (60%)
Containers      4         4         213kB     0B (0%)
Local Volumes   7         0         2.863GB   2.863GB (100%)
Build Cache     9         0         310.6MB   0B
```

Wiedergewinnbar laut Docker: **822.2MB (60%)**.

### Container-Status

```
NAMES             STATUS                SIZE
cosmic-survivor   Up 7 days (healthy)   81.9kB (virtual 53.3MB)
minecraft-web     Up 7 days (healthy)   81.9kB (virtual 68.5MB)
fire-simulator    Up 7 days             24.6kB (virtual 233MB)
festas-redis      Up 7 days (healthy)   24.6kB (virtual 41.1MB)
```

Container: **4/4** laufend, **0** ungesund.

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
Mem:            15Gi       1.2Gi       9.5Gi        40Mi       5.0Gi        14Gi
Swap:          2.0Gi        12Mi       2.0Gi
```

**RAM-Auslastung:** 7 % belegt.
**Swap:** 0 % belegt.

### Top 15 Prozesse nach RAM (RSS)

```
    PID    PPID USER       RSS %MEM %CPU COMMAND
3665905       1 root     167044  1.0 0.0 systemd-journal
3675494       1 mysql    139136  0.8 0.0 mariadbd
3668362       1 root     119460  0.7 0.1 dockerd
3668775 3668666 fire     109560  0.6 0.0 next-server (v
4132130       1 root     80304  0.5  0.1 fail2ban-server
2201092       1 root     74476  0.4  0.1 containerd
 143465  143460 www-data 48584  0.3  0.0 php-fpm8.3
 486664  143460 www-data 44764  0.2  0.0 php-fpm8.3
 497960  143460 www-data 43796  0.2  0.0 php-fpm8.3
3669043       1 root     37904  0.2  0.0 wings
 143460       1 root     37668  0.2  0.0 php-fpm8.3
4131764       1 postgres 31436  0.1  0.0 postgres
3675324       1 root     27332  0.1  0.0 multipathd
3675370       1 redis    14664  0.0  0.2 redis-server
      1       0 root     14284  0.0  0.0 systemd
```

### Top 10 Prozesse nach CPU

```
    PID USER     %CPU %MEM COMMAND
 935688 root      100  0.0 ps
 935212 root      1.9  0.0 bash
 935018 root      1.0  0.0 systemd
3668792 pteroda+  0.6  0.0 redis-server
 935161 root      0.4  0.0 sshd
 935208 root      0.3  0.0 sudo
3675370 redis     0.2  0.0 redis-server
2201092 root      0.1  0.4 containerd
3668362 root      0.1  0.7 dockerd
4132130 root      0.1  0.5 fail2ban-server
```

**OOM-Ereignisse (7 Tage):** 0.

## 🩺 Dienste & Health


### Fehlgeschlagene Units

```
● economy-export.service      loaded failed failed Export the per-server richest-players board (CMI balance + LuckPerms rank) into economy.json
● leaderboard-export.service  loaded failed failed Export the player leaderboard (playtime + LuckPerms rank) into leaderboard.json
● plan-players-export.service loaded failed failed Export Plan player counts into players.json for the website
● pteroq.service              loaded failed failed Pterodactyl Queue Worker
```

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
tcp 0.0.0.0:22
tcp 0.0.0.0:3306
tcp 0.0.0.0:443
tcp 0.0.0.0:6379
tcp 0.0.0.0:80
tcp 127.0.0.1:3200
tcp 127.0.0.1:5432
tcp 127.0.0.1:8200
tcp 127.0.0.1:8201
tcp 127.0.0.53%lo:53
tcp 127.0.0.54:53
tcp [::1]:5432
tcp [::1]:6379
tcp 172.18.0.1:6380
tcp *:2022
tcp [::]:22
tcp [::]:443
tcp [::]:80
tcp *:8080
udp 127.0.0.53%lo:53
udp 127.0.0.54:53
udp 128.140.99.121%eth0:68
```

**Etablierte Verbindungen:** 1.

### Konnektivität & DNS

Öffentliche IPv4: `128.140.99.121` · DNS-Auflösung: ja.

## 🔐 Sicherheit


### Firewall

```
Status: active

To                         Action      From
--                         ------      ----
25565/tcp                  ALLOW       Anywhere                   # Velocity Proxy
22/tcp                     ALLOW       Anywhere                  
80/tcp                     ALLOW       Anywhere                  
443/tcp                    ALLOW       Anywhere                  
8080/tcp                   ALLOW       Anywhere                  
8443/tcp                   ALLOW       Anywhere                   # HTTPS
19132/udp                  ALLOW       Anywhere                   # GeyserMC Bedrock
3001                       ALLOW       Anywhere                  
4567/tcp                   ALLOW       Anywhere                  
8100/tcp                   ALLOW       Anywhere                   # Bluemap Webinterface
2022/tcp                   ALLOW       Anywhere                  
25566                      DENY        Anywhere                  
25567                      DENY        Anywhere                  
25568                      DENY        Anywhere                  
8100                       ALLOW       Anywhere                  
8101                       ALLOW       Anywhere                  
3306                       ALLOW       172.25.0.0/16             
25565:25600/tcp            DENY        Anywhere                  
25565:25600/udp            DENY        Anywhere                  
3306/tcp                   ALLOW       172.25.0.0/16             
6379/tcp                   ALLOW       172.25.0.0/16             
25599/tcp                  ALLOW       Anywhere                  
25600/tcp                  ALLOW       Anywhere                  
Nginx Full                 ALLOW       Anywhere                  
27015/udp                  ALLOW       Anywhere                  
27016/udp                  ALLOW       Anywhere                  
25570                      ALLOW       Anywhere                  
8201/tcp                   ALLOW       Anywhere                  
8085/tcp                   ALLOW       Anywhere                  
8804/tcp                   ALLOW       Anywhere                   # Plan Analytics
6380                       DENY        Anywhere                  
25565/tcp (v6)             ALLOW       Anywhere (v6)              # Velocity Proxy
22/tcp (v6)                ALLOW       Anywhere (v6)             
80/tcp (v6)                ALLOW       Anywhere (v6)             
443/tcp (v6)               ALLOW       Anywhere (v6)             
8080/tcp (v6)              ALLOW       Anywhere (v6)             
8443/tcp (v6)              ALLOW       Anywhere (v6)              # HTTPS
19132/udp (v6)             ALLOW       Anywhere (v6)              # GeyserMC Bedrock
3001 (v6)                  ALLOW       Anywhere (v6)             
4567/tcp (v6)              ALLOW       Anywhere (v6)             
8100/tcp (v6)              ALLOW       Anywhere (v6)              # Bluemap Webinterface
2022/tcp (v6)              ALLOW       Anywhere (v6)             
25566 (v6)                 DENY        Anywhere (v6)             
25567 (v6)                 DENY        Anywhere (v6)             
25568 (v6)                 DENY        Anywhere (v6)             
8100 (v6)                  ALLOW       Anywhere (v6)             
8101 (v6)                  ALLOW       Anywhere (v6)             
25565:25600/tcp (v6)       DENY        Anywhere (v6)             
25565:25600/udp (v6)       DENY        Anywhere (v6)             
25599/tcp (v6)             ALLOW       Anywhere (v6)             
25600/tcp (v6)             ALLOW       Anywhere (v6)             
Nginx Full (v6)            ALLOW       Anywhere (v6)             
27015/udp (v6)             ALLOW       Anywhere (v6)             
27016/udp (v6)             ALLOW       Anywhere (v6)             
25570 (v6)                 ALLOW       Anywhere (v6)             
8201/tcp (v6)              ALLOW       Anywhere (v6)             
8085/tcp (v6)              ALLOW       Anywhere (v6)             
8804/tcp (v6)              ALLOW       Anywhere (v6)              # Plan Analytics
6380 (v6)                  DENY        Anywhere (v6)             

```

### Interne Reverse-Proxy-Dienste

Heuristik auf Basis von `docs/infrastructure/PLAN.md` und
`docs/infrastructure/BLUEMAP.md`: diese Ports sind dokumentiert als
**intern-only** und sollen hostseitig nur via Loopback erreichbar sein.
Gewarnt wird bei Bind-Mismatches – also Nicht-Loopback-Binds oder nur `[::1]` trotz nginx-Upstream `127.0.0.1`.
Bestätigte UFW-`ALLOW Anywhere`-Freigaben werden zusätzlich explizit als öffentlich markiert.

| Dienst | Port | Soll | Beobachtung |
|---|---:|---|---|
| Plan Analytics | `8804` | nur via nginx / Host-Loopback | _kein Listener erkannt_ |
| BlueMap Survival | `8102` | nur via nginx / Host-Loopback | _kein Listener erkannt_ |
| BlueMap Mining | `8103` | nur via nginx / Host-Loopback | _kein Listener erkannt_ |

### fail2ban

```
Status
|- Number of jail:	1
`- Jail list:	sshd
```

### Fehlgeschlagene Logins (7 Tage)

Fehlgeschlagene Passwort-Logins: **14864**.

### Letzte Anmeldungen

```
root     pts/0        91.192.12.105    Wed Aug 26 06:49 - 06:52  (00:02)
root     pts/0        213.244.61.249   Sun Aug 23 17:36 - 17:44  (00:08)
root     pts/0        213.244.61.249   Sun Aug 23 17:19 - 17:21  (00:02)
root     pts/0        213.244.61.249   Sun Aug 23 16:33 - 16:59  (00:25)
root     pts/0        213.244.61.249   Sun Aug 23 16:22 - 16:33  (00:11)
```

## 📦 Paket-Updates

Verfügbare Updates: **21** (davon sicherheitsrelevant: **18**).

⚠️ **Reboot erforderlich** (`reboot-required` vorhanden).
```
linux-image-6.8.0-139-generic
linux-base
libc6
linux-image-6.8.0-142-generic
linux-base
linux-image-6.8.0-146-generic
linux-base
linux-image-6.8.0-147-generic
linux-base
linux-image-6.8.0-149-generic
linux-base
libc6
linux-image-6.8.0-151-generic
linux-base
```

### Aktualisierbare Pakete (Auszug)

```
Inst python3.12-venv [3.12.3-1ubuntu0.17] (3.12.3-1ubuntu0.18 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64]) []
Inst libexpat1 [2.6.1-2ubuntu0.7] (2.6.1-2ubuntu0.8 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64]) []
Inst libpython3.12t64 [3.12.3-1ubuntu0.17] (3.12.3-1ubuntu0.18 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64]) []
Inst python3.12 [3.12.3-1ubuntu0.17] (3.12.3-1ubuntu0.18 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64]) []
Inst libpython3.12-stdlib [3.12.3-1ubuntu0.17] (3.12.3-1ubuntu0.18 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64]) []
Inst python3.12-minimal [3.12.3-1ubuntu0.17] (3.12.3-1ubuntu0.18 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64]) []
Inst libpython3.12-minimal [3.12.3-1ubuntu0.17] (3.12.3-1ubuntu0.18 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
Inst sqlite3 [3.45.1-1ubuntu2.9] (3.45.1-1ubuntu2.11 Ubuntu:24.04/noble-updates [amd64]) []
Inst libsqlite3-0 [3.45.1-1ubuntu2.9] (3.45.1-1ubuntu2.11 Ubuntu:24.04/noble-updates [amd64])
Inst rsync [3.2.7-1ubuntu1.5] (3.2.8-0ubuntu0.24.04.1 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
Inst ca-certificates [20260816ubuntu0.24.04.2] (20261130ubuntu0.24.04.1 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [all])
Inst libicu74 [74.2-1ubuntu3.1] (74.2-1ubuntu3.2 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
Inst libslang2 [2.3.3-3build2] (2.3.3-3ubuntu0.1 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
Inst docker-compose-plugin [5.8.0-1~ubuntu.24.04~noble] (5.8.1-1~ubuntu.24.04~noble Docker CE:noble [amd64])
Inst jq [1.7.1-3ubuntu0.24.04.2] (1.7.1-3ubuntu0.24.04.3 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64]) []
Inst libjq1 [1.7.1-3ubuntu0.24.04.2] (1.7.1-3ubuntu0.24.04.3 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
Inst libdbi-perl [1.643-4ubuntu0.4] (1.643-4ubuntu0.5 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
Inst libevent-core-2.1-7t64 [2.1.12-stable-9ubuntu2.2] (2.1.12-stable-9ubuntu2.3 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
Inst libsasl2-modules-db [2.1.28+dfsg1-5ubuntu3.1] (2.1.28+dfsg1-5ubuntu3.2 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
Inst libsasl2-2 [2.1.28+dfsg1-5ubuntu3.1] (2.1.28+dfsg1-5ubuntu3.2 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
Inst libsasl2-modules [2.1.28+dfsg1-5ubuntu3.1] (2.1.28+dfsg1-5ubuntu3.2 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
```

## 📜 Log-Analyse (7 Tage)

Journald: **16669** Fehler, **65087** Warnungen (7 Tage).

### Häufigste Fehlermeldungen

```
  12501 systemd[#]: Failed to start plan-players-export.service - Export Plan player counts into players.json for the website.
   2014 systemd[#]: Failed to start leaderboard-export.service - Export the player leaderboard (playtime + LuckPerms rank) into leaderboard.json.
   2014 systemd[#]: Failed to start economy-export.service - Export the per-server richest-players board (CMI balance + LuckPerms rank) into economy.json.
     91 sshd[#]: error: kex_exchange_identification: read: Connection reset by peer
     36 sshd[#]: error: kex_protocol_error: type # seq # [preauth]
      8 sshd[#]: error: Protocol major versions differ: # vs. #
      2 sshd[#]: fatal: userauth_finish: send failure packet: Connection reset by peer [preauth]
      1 sshd[#]: fatal: userauth_pubkey: parse publickey packet: incomplete message [preauth]
      1 sshd[#]: error: maximum authentication attempts exceeded for root from #.#.#.# port # ssh# [preauth]
      1 sshd[#]: error: beginning MaxStartups throttling
```

Kernel-I/O-/Dateisystem-Fehler (7 Tage): **0**.

## 🌡️ Datenträger-Gesundheit & Sensoren

_smartctl (smartmontools) nicht installiert – SMART-Check übersprungen._

## 🔏 TLS-Zertifikate

- `mc.festas-builds.com`: gültig bis Jan 16 15:43:58 2027 GMT (**45 Tage**).

## 🗄️ Backups (Heuristik)

- `/var/backups` (0B); neueste Datei: 2026-12-02+00:00:00.4507678000 /var/backups/dpkg.arch.0

> Aufbewahrung/Off-Site siehe [docs/infrastructure/BACKUPS.md](../../docs/infrastructure/BACKUPS.md).

## 🧹 Aufräum-Kandidaten

Diese Posten lassen sich typischerweise gefahrlos freigeben. Im Modus
`maintain`/`full` erledigt der Agent die mit **(auto)** markierten Punkte.

| Kandidat | Umfang | Aktion |
|---|---|---|
| APT-Paketcache | 0B | `apt-get clean` **(auto)** |
| Journald-Logs | aktuell ? | `journalctl --vacuum-time=14d` **(auto)** |
| Docker (dangling/build-cache) | 822.2MB (60%) | `docker system prune -f` **(auto)** |
| Verwaiste Pakete/Kernel | variabel | `apt-get autoremove --purge` **(auto)** |
| Temp-Dateien | `/tmp` (0B) | `systemd-tmpfiles --clean` **(auto)** |

> **Nie automatisch gelöscht:** Welten, Spielerdaten, Datenbanken, Backups
> und Docker-**Volumes**. Diese werden nur analysiert.

## 🔧 Durchgeführte Wartungsaktionen


**Freigegebener Speicher in diesem Lauf:** 281MB.

➡️ Nach den Updates ist ein **Reboot erforderlich**.

**Protokoll:**
- Paket-Updates installiert (apt-get upgrade, all).
- Verwaiste Pakete/Kernel entfernt (autoremove --purge).
- APT-Paketcache geleert (clean).
- Journald eingedampft (time=14d, size=500M).
- Docker aufgeräumt (dangling Images, gestoppte Container, Build-Cache).
- Alte Temp-Dateien nach systemd-Policy bereinigt.

---

<sub>Erzeugt am 2026-12-02 02:05:54 UTC · Modus `full` ·
Details/Anpassung: [tools/server-maintenance/README.md](../../tools/server-maintenance/README.md)</sub>
