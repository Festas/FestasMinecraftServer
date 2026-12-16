# Redis (Festas Minecraft network)

Central Redis instance for the network. It is used for:

- **LuckPerms messaging** — live push of rank/permission changes to all four
  servers (Lobby, RPG, Survival, Skyblock) so changes apply instantly instead of
  polling the database. Data itself stays in MariaDB (`s4_perms`).
- **HuskSync session cache** — temporary player data during server switches.

See [`docs/infrastructure/DATENBANKEN.md`](../../docs/infrastructure/DATENBANKEN.md).

## Files

| File | Purpose |
|------|---------|
| `docker-compose.redis.yml` | Redis service definition (image, port binding, persistence, healthcheck). |
| `docker-compose.redis.ai.yml` | Optional overlay to join a pre-existing, verified private Docker network; never publishes another port. |
| `redis.conf` | Redis configuration. `__REDIS_PASSWORD__` is replaced with `REDIS_PASSWORD` at deploy time and the ACL file is loaded. |
| `users.acl` | ACL templates. The legacy `default` user keeps full access for compatibility; the three AI users are off unless all AI secrets are set. |
| `render_acl.py` | Renders SHA-256 ACL hashes. With all three AI secrets it enables `ai_bridge`, `ai_bot`, `ai_status` with least-privilege rules for the FestasAIBridge protocol (`festas:ai:*` only, no admin, scripting or Pub/Sub). |

## Deployment

Redis is deployed by the **[`deploy-redis`](../../.github/workflows/deploy-redis.yml)**
GitHub Actions workflow. It runs automatically when files under `infra/redis/**`
change on `main`, and can also be started manually via *Run workflow*
(`workflow_dispatch`).

The workflow:

1. Injects `REDIS_PASSWORD` into `redis.conf` and renders its ACL hash. Optional
   `AI_BRIDGE_REDIS_PASSWORD`, `AI_BOT_REDIS_PASSWORD`, and
   `AI_STATUS_REDIS_PASSWORD` secrets must be set together as independent
   64-character lowercase hex values generated from 32 random bytes; they are
   stored as ACL hashes only. If all three are present the AI users are
   enabled with the allowlists in `render_acl.py`; otherwise they stay off.
2. Copies the config, ACL, and Compose files to `~/festas-redis`. The directory
   is locked down to mode `700`, so the ACL hashes stay private to the deploy
   user (files are mode `644` so the in-container `redis` user can read them).
3. Runs `docker compose up -d` and waits for the container to become healthy.
   The healthcheck authenticates through `REDISCLI_AUTH`, not a command-line
   argument.

The legacy `default` ACL user retains full access to every key, channel, and
command, as required for existing LuckPerms/HuskSync compatibility. It is not
an isolated identity. AI users `ai_bridge`, `ai_bot`, and `ai_status` follow
the public FestasAIBridge protocol (Festas/FestasAIArchitect): the Bridge consumes
the `festas:ai:rpc:requests` stream and writes replies/snapshots, the Bot may
only `XADD` requests and read replies/snapshots, the status exporter may only
read `festas:ai:public_status`. Allowed and denied cases are covered by
`tests/test_acl.py`. The Bridge password reaches Paper via
`deploy-survival.yml`; see `docs/plugins/PaperAIBridge.md`.

The deployed config and ACL hashes are protected in the Redis directory.
Changing the ACL requires a Redis redeploy/recreate; existing LuckPerms clients
reconnect using the unchanged `REDIS_PASSWORD`.

### Manual run on the server

```bash
cd ~/festas-redis
docker compose -f docker-compose.redis.yml up -d
docker compose -f docker-compose.redis.yml ps
```

## Configuration used by the plugins

The LuckPerms configs (`*/plugins/LuckPerms/config.yml`) must point at this
instance to enable live messaging:

```yaml
messaging-service: redis
redis:
  enabled: true
  address: 172.18.0.1:6380
  username: ''
  password: '__REDIS_PASSWORD__'   # injected by the server deploy workflows
```

## Private AI network (not enabled by default)

After verifying the actual host topology and all members of a dedicated Docker
network, a manual `deploy-redis` run may set `ai_network` to that existing
network's name. This overlays `docker-compose.redis.ai.yml` and gives Redis the
in-network alias `redis` on port `6379`. No additional host port is published.
Without that explicit input, the Redis container is not attached to an AI
network.

The operator must create/secure the network and inspect its membership before
using it; declaring a Compose network `external` does not isolate it.
Pterodactyl/Wings networking must be checked on the live host. In a container,
`localhost`/`127.0.0.1` addresses that container itself, not the host or another
Compose service. The private overlay is a connectivity path only, not an ACL.
Do not start AI clients unless all three AI secrets are set.

## Koexistenz mit dem Pterodactyl-Panel-Redis

Auf dem Host läuft zusätzlich eine **native** Redis-Instanz (apt + systemd), die das
**Pterodactyl-Panel** für Cache/Session/Queue nutzt. Sie hört auf
`127.0.0.1:6379`. Beide Instanzen sind bewusst getrennt:

| Instanz | Art | Erreichbar unter | Passwort | Genutzt von |
|---------|-----|------------------|----------|-------------|
| Panel-Redis | nativ (systemd) | `127.0.0.1:6379` | Panel-`.env` | Pterodactyl |
| Game-Redis (dieses Verzeichnis) | Docker `festas-redis` | `172.18.0.1:6380` | `REDIS_PASSWORD`-Secret | LuckPerms, HuskSync |

Weil der Container den Port nur auf **Host-Port `6380`** (der interne Container-Port
bleibt `6379`) und nur auf der Bridge-IP veröffentlicht, kollidiert er nicht mit
der nativen Redis auf `6379`. Der Host-Port ist über die Variable
`REDIS_HOST_PORT` (Default `6380`) bzw. den `host_port`-Input des Workflows
überschreibbar. Der Panel-Redis bleibt dabei **unangetastet**.

## Security notes

- The port is published only on the internal bridge IP
  (`REDIS_BIND_IP`, default `172.18.0.1`) and on host port `REDIS_HOST_PORT`
  (default `6380`), never `0.0.0.0`. Additionally close port `6380` in the host
  firewall so Redis is not reachable from the internet.
- Authentication is mandatory. The default user's password remains
  `REDIS_PASSWORD`; real credentials are **never** committed, only placeholders.
  Healthcheck output does not include credentials.
- If the host does not expose `172.18.0.1`, override the bind IP via the
  workflow's `bind_ip` input with a private, non-loopback IPv4 address. The
  workflow rejects public, loopback, and link-local addresses.
  Likewise the host port can be changed via the `host_port` input (or a
  `REDIS_HOST_PORT` entry in `~/festas-redis/.env`) if `6380` is already taken.

## Persistence & backups

RDB snapshots are written to `redis-data/dump.rdb` next to the compose file,
matching [`docs/infrastructure/BACKUPS.md`](../../docs/infrastructure/BACKUPS.md)
and [`docs/DISASTER_RECOVERY.md`](../../docs/DISASTER_RECOVERY.md).

## Migration, rollback, and rotation

1. **Integration gate:** the allowlists are derived from the public Bridge
   protocol; any protocol change in FestasAIArchitect must update
   `render_acl.py` and its tests first.
2. Run `python3 -m unittest discover -s infra/redis/tests -v` on a host with
   Docker available. It starts Redis in an isolated `--network none` container
   and verifies the legacy authenticated default user, ACL password hashing,
   and allowed/denied commands for each AI identity.
3. During a scheduled maintenance window, deploy the base config first and
   verify health, LuckPerms messaging, and HuskSync behavior. The Redis
   container is recreated by the workflow, so existing clients may briefly
   reconnect; the RDB data directory is retained.
4. Only after network membership review, attach the optional private network
   with the manual workflow input. Verify the Bot resolves `redis:6379` from
   that network; never substitute `localhost` unless Redis is in the same
   container. Do not start AI clients unless all three AI secrets are set.
5. To roll back, stop the AI clients, run `deploy-redis` with `ai_network`
   empty, and restore the previously reviewed ACL/config if applicable. This
   removes the Redis network attachment without changing the existing
   host-port binding or deleting `redis-data`; verify legacy clients afterward.
6. To rotate credentials, update all three optional AI GitHub secrets together
   and rerun the workflow with the verified network name (or empty to keep it
   detached). The workflow injects only hashes, never logs secret values, and
   still keeps the users disabled. Once an audited ACL and application-side
   secret injection exist, rotate during maintenance and update the Bot and
   Paper runtime secret stores together; this repository does not yet inject
   those runtime environment variables.

No live host access or production deployment was performed. Topology
inspection and protocol-derived ACL activation remain explicit integration
gates.
