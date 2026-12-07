# Self-host the backend

Docker Compose runs the API and a SQLite database for the installed clients.
The service binds to loopback by default. Accounts are required. The standard
container runs without an AI service, provider credentials, or a hosted account.

## Start the service

From the repository root:

```sh
touch .env
docker compose up -d --build
docker compose ps
curl -fsS http://127.0.0.1:8010/api/health
curl -fsS http://127.0.0.1:8010/api/ready
```

The health endpoint checks that the process responds. The readiness endpoint
also checks that the existing SQLite database can answer a query.

Optional settings in `.env`:

| Setting | Effect |
| --- | --- |
| `RESEARCH_BIND_ADDR` | Host address for the API port. Defaults to `127.0.0.1`. For private tailnet access, use the host's Tailscale address or put Tailscale Serve in front of the loopback listener. |
| `RESEARCH_BIND_PORT` | Host port. Defaults to `8010`. |
| `RESEARCH_INVITE_CODE` | Requires an invite for new account creation when set. Use an ASCII code if sending it as an HTTP header. |

Keep `.env` and data files out of Git. The container runs as UID 10001 and stores
the database in the Compose-managed volume mounted at `/data`. The container
filesystem is read-only, with writable mounts for `/data` and temporary files.

## Create an account

Send a JSON registration request to `POST /api/auth/register` with `email` and
`password`. When invites are enabled, supply `invite_code` in that request
or `X-Invite-Code` as a header. First-time Google sign-in also accepts
`X-Invite-Code` on deployments with Google sign-in configured. Existing
accounts can sign in as usual.

Use the returned token as `Authorization: Bearer <token>` on account data
requests. Use HTTPS when connecting off the host. The default Compose command
ignores forwarded client headers. Behind a proxy, IP-based throttles may
group requests under the proxy's address. Keep the listener private and apply
rate limits at the proxy if you share the service.

## Back up and upgrade

Stop the service before copying the complete data directory, including any
SQLite WAL or SHM files. From the repository root:

```sh
docker compose stop research
docker compose cp research:/data ../notaeo-backup
docker compose up -d
```

Choose a fresh backup destination outside any shared or version-controlled
directory. The backup contains all account and notebook data. After backing up,
update the checkout and run `docker compose up -d --build`. The backend applies
schema updates at startup.
