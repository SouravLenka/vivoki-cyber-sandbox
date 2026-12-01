# AWS EC2 Ubuntu deployment

Target: Ubuntu EC2 instance at `13.220.125.42`, exposed on TCP port 80. Use a restricted SSH source range and do not expose the backend port publicly.

## 1. Connect

```bash
ssh -i /path/to/your-key.pem ubuntu@13.220.125.42
```

## 2. Install Docker Engine and Compose plugin

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl git
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list >/dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker $USER
newgrp docker
docker --version
docker compose version
```

## 3. Clone and configure

```bash
git clone <YOUR_REPOSITORY_URL> vivoki-cyber-sandbox
cd vivoki-cyber-sandbox
cp .env.example .env
nano .env
```

For this host, set `CORS_ORIGINS=http://13.220.125.42`. Keep `ANTHROPIC_API_KEY` blank unless the optional reviewer is deliberately enabled. For a production deployment, prefer managed PostgreSQL and a managed secret store rather than embedding secrets in `.env`.

## 4. Build and start

```bash
docker compose up -d --build
docker compose ps
docker compose logs -f --tail=100
```

Open `http://13.220.125.42` in a browser.

## 5. Security group

Inbound rules:

- TCP 80 from the intended audience (for a public demo, `0.0.0.0/0`).
- TCP 22 from your trusted administrator IP only.
- Do not add inbound rules for 3000 or 8000; those services are internal to the Compose network.

## 6. Verify health

```bash
curl -fsS http://127.0.0.1/health
curl -fsS http://127.0.0.1/api/v1/scenario | head
```

Expected health response: `{"status":"ok","service":"vivoki-backend"}`.

## 7. Logs and updates

```bash
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f nginx
# Update after pulling the desired commit:
git pull
docker compose up -d --build
```

## 8. SQLite backup

The named Docker volume `vivoki_data` stores `/app/data/vivoki.db`. Back up before updates and on a regular schedule:

```bash
mkdir -p backups
docker compose exec -T backend sh -c 'sqlite3 /app/data/vivoki.db ".backup /app/data/vivoki-backup.db"' || true
docker cp "$(docker compose ps -q backend)":/app/data/vivoki-backup.db "backups/vivoki-$(date +%F-%H%M).db"
```

For higher reliability, stop writes or use SQLite's online backup API / a volume snapshot and test restore procedures. A backup that has never been restored is not a verified backup.

## 9. HTTPS

For a domain, point DNS A record to `13.220.125.42`, then configure TLS termination. One straightforward option is Certbot with Nginx on the host or a dedicated reverse-proxy container. Restrict direct container access and redirect HTTP to HTTPS. The provided Nginx config is intentionally HTTP-only for the initial IP-based deployment.

## Optional systemd

Docker containers already use `restart: unless-stopped`; enable Docker at boot:

```bash
sudo systemctl enable docker
sudo systemctl status docker
```
