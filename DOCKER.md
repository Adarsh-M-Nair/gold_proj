# Running GoldSafe with Docker Compose

This guide runs the complete application on one computer with Docker Compose. Other computers connect to that computer through its frontend; they do not need Docker unless they are hosting their own copy.

## What runs

Compose starts PostgreSQL with pgvector, Redis, MinIO object storage, a one-time MinIO bucket initializer, the Django backend, a Celery worker, the ML service, and the frontend. The frontend's Nginx serves the web application and forwards `/api/` requests to Django inside the Compose network. Only the frontend is published to the host by default, on port `8080`.

PostgreSQL and Redis data, and MinIO objects, are stored in named Docker volumes. The `Dataset/` folder must be present alongside `compose.yaml`; it is mounted read-only into the backend and worker.

## 1. Install prerequisites

Install Docker Desktop on Windows or macOS, or Docker Engine plus the Compose plugin on Linux. Start Docker Desktop or the Docker service before continuing. Install Git if you will clone the project from a Git repository.

Verify the installation:

```text
docker --version
docker compose version
docker info
```

On Linux, if Docker requires elevated permissions, prefix Docker commands with `sudo`, or configure Docker permissions according to Docker's official instructions. Do not make the Docker socket or daemon available to untrusted users.

## 2. Get the project onto the host

Clone your repository, or copy the complete project folder to the computer that will host the containers. Preserve the `Dataset/` directory and the `backend/`, `frontend/`, and `ml_service/` directories.

Example using Git:

```bash
git clone YOUR_REPOSITORY_URL gold_proj
cd gold_proj
```

On Windows PowerShell, change to the directory containing `compose.yaml`, for example:

```powershell
Set-Location C:\path\to\gold_proj
```

Make sure `compose.yaml` is in the current directory. Validate the Compose configuration after creating `.env` in the next step.

## 3. Create and configure `.env`

The repository's `.env.example` contains local-development placeholders, including weak sample passwords. Never deploy those sample values. Make a private `.env` file next to `compose.yaml` and replace its secrets before starting the services.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
notepad .env
```

Linux or macOS:

```bash
cp .env.example .env
nano .env
```

Generate a Django secret and two strong passwords. Run the first command once and the second command twice; put each generated value into the corresponding `.env` setting. Generate a different value for each secret.

Windows PowerShell (requires Python):

```powershell
py -c "import secrets; print(secrets.token_urlsafe(48))"
py -c "import secrets; print(secrets.token_urlsafe(32))"
```

Linux or macOS:

```bash
python3 -c 'import secrets; print(secrets.token_urlsafe(48))'
python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
```

Set at least these values in `.env`:

```dotenv
DJANGO_SECRET_KEY=PASTE_A_UNIQUE_VALUE_AT_LEAST_50_CHARACTERS
DJANGO_DEBUG=false
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DJANGO_SECURE_SSL_REDIRECT=false
DJANGO_SECURE_HSTS_SECONDS=0
DJANGO_SESSION_COOKIE_SECURE=false
DJANGO_CSRF_COOKIE_SECURE=false

POSTGRES_DB=goldsafe
POSTGRES_USER=goldsafe
POSTGRES_PASSWORD=PASTE_A_UNIQUE_STRONG_PASSWORD

MINIO_ROOT_USER=goldsafe-admin
MINIO_ROOT_PASSWORD=PASTE_ANOTHER_UNIQUE_STRONG_PASSWORD
OBJECT_STORAGE_BUCKET=goldsafe-private
OBJECT_STORAGE_PUBLIC_ENDPOINT_URL=http://localhost:9000
MINIO_API_CORS_ALLOW_ORIGIN=http://localhost:8080
FRONTEND_PORT=8080
```

Use a URL-safe value for `POSTGRES_PASSWORD`, because Compose inserts it into a PostgreSQL connection URL. The `DJANGO_SECRET_KEY` must have at least 50 characters when `DJANGO_DEBUG=false`. Keep `DJANGO_DEBUG=false` outside local development.

For remote access over a local network, replace `localhost` in `DJANGO_ALLOWED_HOSTS` with the host's LAN IP address or DNS name. For example:

```dotenv
DJANGO_ALLOWED_HOSTS=192.168.1.25,localhost,127.0.0.1
```

Do not put a URL scheme or port in `DJANGO_ALLOWED_HOSTS`. Keep `.env` private and out of Git; do not send it to other users or publish it in issue trackers.

## 4. Validate and start the containers

Run these commands from the directory containing `compose.yaml`:

```text
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

The first run can take several minutes because Docker downloads base images and builds the backend, frontend, and ML service images. The backend applies database migrations during startup. Wait until the backend reports healthy:

```text
docker compose ps
```

Inspect startup logs if a service is still starting or has exited:

```text
docker compose logs --tail=100
docker compose logs --follow backend
docker compose logs --follow ml-service
```

Press `Ctrl+C` to stop following logs; this does not stop the containers.

## 5. Open the application

On the host computer, open:

```text
http://localhost:8080
```

From another computer on the same network, open `http://HOST_LAN_IP:8080`, for example `http://192.168.1.25:8080`. Find the host's LAN address with:

Windows PowerShell:

```powershell
ipconfig
```

Linux:

```bash
hostname -I
```

macOS:

```bash
ipconfig getifaddr en0
```

Allow inbound TCP port `8080` through the host firewall only for the trusted network. For example, on Ubuntu with UFW:

```bash
sudo ufw allow from 192.168.1.0/24 to any port 8080 proto tcp
sudo ufw status
```

Change the example subnet to match your LAN. On Windows, create an inbound firewall rule for TCP port 8080 and restrict its remote addresses to the trusted LAN. Do not expose this plain-HTTP setup directly to the public internet; use the HTTPS setup below for public access.

The API health endpoint is available through the frontend proxy:

```text
http://HOST_LAN_IP:8080/api/v1/system/health/
```

## 6. Public access with a domain and HTTPS (recommended)

For public hosting, use a Linux VPS with a public IP address and a DNS name such as `app.example.com`. Add an `A` record pointing the name to the VPS IP. Allow inbound TCP ports `80` and `443` in the cloud firewall and host firewall. Restrict SSH to trusted IP addresses. Do not publish PostgreSQL, Redis, or the MinIO console to the public internet.

Install Caddy on Ubuntu or Debian using its official package repository:

```bash
sudo apt update
sudo apt install -y debian-keyring debian-archive-keyring apt-transport-https curl gnupg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | sudo gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | sudo tee /etc/apt/sources.list.d/caddy-stable.list
sudo apt update
sudo apt install -y caddy
```

On the VPS, edit `.env` and set the production domain and HTTPS settings:

```dotenv
DJANGO_ALLOWED_HOSTS=app.example.com
DJANGO_DEBUG=false
DJANGO_SECURE_SSL_REDIRECT=true
DJANGO_SESSION_COOKIE_SECURE=true
DJANGO_CSRF_COOKIE_SECURE=true
DJANGO_SECURE_HSTS_SECONDS=0
```

If browser uploads or downloads use MinIO presigned URLs, give MinIO its own DNS name and route it through HTTPS too:

```dotenv
OBJECT_STORAGE_PUBLIC_ENDPOINT_URL=https://storage.example.com
MINIO_API_CORS_ALLOW_ORIGIN=https://app.example.com
```

Create the `storage.example.com` DNS record pointing to the same VPS. The current Compose file binds MinIO's API and console to the host's loopback interface, so a host-installed Caddy can proxy the API without making MinIO's ports directly public.

Edit `/etc/caddy/Caddyfile`:

```caddyfile
app.example.com {
    reverse_proxy 127.0.0.1:8080
}

storage.example.com {
    reverse_proxy 127.0.0.1:9000
}
```

The storage site is only needed if the application returns MinIO URLs for browsers to access. Never expose the MinIO console on port `9001` publicly.

For a public server, change the `frontend` port mapping in `compose.yaml` so it is reachable only from the host, not directly from the internet:

```yaml
  frontend:
    build: ./frontend
    ports:
      - "127.0.0.1:${FRONTEND_PORT:-8080}:80"
```

Then reload Caddy and start or update the Compose deployment:

```bash
sudo systemctl reload caddy
sudo systemctl status caddy --no-pager
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

Once HTTPS works and the app has been verified, you may set `DJANGO_SECURE_HSTS_SECONDS=31536000` and redeploy. HSTS tells browsers to require HTTPS for the domain; do not enable it until HTTPS is confirmed and the domain will remain HTTPS-only.

Check the site and health endpoint:

```bash
curl -I https://app.example.com/
curl https://app.example.com/api/v1/system/health/
```

## 7. Common maintenance commands

Run all commands from the project directory:

```text
# Show service state
docker compose ps

# Follow all service logs
docker compose logs --follow

# Follow logs for one service
docker compose logs --follow backend

# Restart services
docker compose restart

# Rebuild and apply code/configuration updates
docker compose up --build -d

# Stop and remove containers and the Compose network, preserving named data volumes
docker compose down
```

To update from Git, first preserve your `.env` and any local changes, then run:

```bash
git pull
docker compose up --build -d
docker compose ps
```

`docker compose down` preserves the PostgreSQL, Redis, and MinIO named volumes. **Do not run `docker compose down --volumes` or `docker volume prune`** unless you intentionally want to delete persistent application data. Back up important database and object-storage data regularly and test that you can restore it.

## Troubleshooting

- **Compose says a required variable is missing:** Ensure `.env` exists next to `compose.yaml`, contains `POSTGRES_PASSWORD`, `DJANGO_SECRET_KEY`, and `MINIO_ROOT_PASSWORD`, and that you ran Compose from that directory.
- **A container exits or stays unhealthy:** Run `docker compose ps` and `docker compose logs --tail=200 SERVICE_NAME` (for example, `backend`, `postgres`, or `ml-service`).
- **The page works on the host but not another computer:** Check that both devices are on a reachable network, the host LAN IP is correct, port `8080` is allowed by the firewall, and that the client can reach the host.
- **Django reports a disallowed host:** Add the hostname or IP (without scheme or port) to `DJANGO_ALLOWED_HOSTS`, then run `docker compose up -d --force-recreate backend`.
- **A browser upload fails on a remote/public deployment:** Verify that `OBJECT_STORAGE_PUBLIC_ENDPOINT_URL` is reachable from the browser, that the MinIO API is routed to it, and that `MINIO_API_CORS_ALLOW_ORIGIN` exactly matches the app's origin.
- **A service cannot start because its port is already in use:** Change the corresponding host port in `.env` (`FRONTEND_PORT`, `MINIO_PORT`, or `MINIO_CONSOLE_PORT`) and recreate services with `docker compose up -d`.
