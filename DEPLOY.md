# Deploy guide: from an empty server to your own domain

What you get: the site at `https://cinema.example.com`, running in Docker, with HTTPS from Cloudflare.

How it works:

```
visitor -> Cloudflare (HTTPS) -> tunnel -> api container -> PostgreSQL container
```

The tunnel is a small program that connects **from** your server **to** Cloudflare.
So you open no web ports and install no certificates, and visitors never see the server's IP.

**You need**

- a server with Ubuntu 22.04, 24.04 or 26.04, 1 GB of RAM or more, and its IP and root password
- a domain name
- a free Cloudflare account: https://dash.cloudflare.com/sign-up

Replace `SERVER_IP`, `example.com` and `you@example.com` with your own values everywhere.
Each block says where to run it: **PC** (PowerShell) or **server**.

---

## 1. Connect to the server

**PC:**

```
ssh root@SERVER_IP
```

Type `yes` the first time, then the password. Nothing appears while you type it, that is normal.

**Server:** choose a new root password, install updates, close every port except SSH:

```
passwd
```

```
apt update && apt -y upgrade && apt -y install git curl ca-certificates ufw openssl
```

```
ufw allow OpenSSH && ufw --force enable
```

If the server has 1 GB of RAM, add swap so the build does not run out of memory
(skip this if `swapon --show` already prints something):

```
fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile && echo '/swapfile none swap sw 0 0' >> /etc/fstab
```

## 2. Install Docker

**Server:** paste the whole block. These are the steps from
[Docker's own guide](https://docs.docker.com/engine/install/ubuntu/).

```
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF
apt update
apt -y install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Check:

```
docker run --rm hello-world
```

You should see `Hello from Docker!`.

## 3. Download the project from GitHub

**Server:**

```
git clone https://github.com/Dilmurod-SOS-IT-AC/movie_api.git /opt/movie_api
```

```
cd /opt/movie_api/cinema_api
```

The repository is public, so no key is needed. If you make it private later, create a key on the
server with `ssh-keygen -t ed25519`, add `~/.ssh/id_ed25519.pub` in GitHub under
repository > Settings > Deploy keys, and clone `git@github.com:Dilmurod-SOS-IT-AC/movie_api.git`.

## 4. Create the settings file

**Server:** this copies the example and fills in two random secrets:

```
cp .env.example .env && chmod 600 .env
```

```
sed -i "s/^SECRET_KEY=.*/SECRET_KEY=$(openssl rand -hex 32)/; s/^DB_PASSWORD=.*/DB_PASSWORD=$(openssl rand -hex 24)/" .env
```

Do this once. PostgreSQL remembers the first `DB_PASSWORD`, so changing it later in `.env` breaks the
connection. Never commit `.env` to GitHub or send it to anyone.

## 5. Start the site

**Server:**

```
docker compose up -d --build --wait
```

The first start takes a few minutes. The tables are created automatically. Check:

```
curl http://127.0.0.1:8000/health
```

Expected answer: `{"database":"ok"}`.

Want to see it before the domain is ready? **PC**, in a new PowerShell window:

```
ssh -L 8000:127.0.0.1:8000 root@SERVER_IP
```

Keep it open and visit http://127.0.0.1:8000 in your browser.

## 6. Connect the domain to Cloudflare

1. Open https://dash.cloudflare.com, go to **Domains** and select **Onboard a domain**.
2. Enter `example.com`, select **Continue** and choose the **Free** plan.
3. Check the DNS records it found. If the domain already has email or other sites, keep their records.
4. Cloudflare shows two nameservers, like `ada.ns.cloudflare.com`.
5. Open the site where you **bought** the domain, find **Nameservers** (DNS servers), delete the old
   ones and enter those two. If DNSSEC is on there, turn it off first.
6. Wait until the domain is **Active** in Cloudflare. Usually minutes to a few hours, at most about a day.

If you buy the domain from Cloudflare itself, skip this step.

## 7. Connect the site to the domain

**In Cloudflare:**

1. Go to **Networking > Tunnels** and select **Create a tunnel**.
2. Name it `cinema` and select **Create Tunnel**.
3. Cloudflare shows an install command. **Do not run it**: the project already includes this program.
   Copy only the long token from it, the part that starts with `eyJ`. Leave the page open.

The token is a password: anyone who has it can answer in place of your site.

**Server:** open the settings:

```
nano .env
```

At the bottom, remove the `#` from two lines and paste the token:

```
COMPOSE_PROFILES=tunnel
TUNNEL_TOKEN=eyJ...your token...
```

Save with `Ctrl+O`, `Enter`, and exit with `Ctrl+X`. Then:

```
docker compose up -d --wait
```

**In Cloudflare:**

4. When the page says the tunnel is connected, select **Continue**.
5. Open the tunnel, go to the **Routes** tab, select **Add route**, then **Published application**.
6. Subdomain: `cinema` (or empty for plain `example.com`). Domain: `example.com`.
7. Service URL: `http://api:8000`. Exactly this, **not** `localhost`: `api` is the container's name.
8. Select **Add route**. Cloudflare creates the DNS record itself.
9. Open your domain's **SSL/TLS > Edge Certificates** and turn on **Always Use HTTPS**.

Open `https://cinema.example.com`. The site is live.

If it says a DNS record already exists, delete the old record for that name in **DNS > Records**
and add the route again.

## 8. Make yourself an admin

1. Register on the site with your email.
2. **Server**, in `/opt/movie_api/cinema_api`:

```
docker compose exec api python -m app.make_admin you@example.com
```

3. Reload the page. **Управление** appears in the menu, where you add movies and screenings.

---

## Update the site after changing the code

**PC**, in the project folder:

```
git add -A
```

```
git commit -m "What I changed"
```

```
git push
```

Wait for the green check mark in the **Actions** tab on GitHub. The server takes code from the
`main` branch, so if you worked on another branch, merge it first.

**Server:**

```
cd /opt/movie_api && git pull && cd cinema_api && docker compose up -d --build --wait
```

Movies, users and tickets stay. The site is down for a few seconds.

## Backup

**Server**, in `/opt/movie_api/cinema_api`:

```
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB"' > ~/cinema-$(date +%F).dump
```

**PC**, copy it to yourself:

```
scp root@SERVER_IP:cinema-*.dump .
```

Restore. This **replaces** the current data:

```
docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists' < ~/cinema-2027-01-01.dump
```

## If something is wrong

Always look at these two first, in `/opt/movie_api/cinema_api`:

```
docker compose ps
```

```
docker compose logs --tail 50
```

| What you see | What to do |
| --- | --- |
| `set DB_PASSWORD in .env` or `set SECRET_KEY in .env` | Step 4 was skipped |
| `password authentication failed` | `DB_PASSWORD` changed after the first start. Put the old one back |
| `port is already allocated` | Another program uses port 8000. Set `API_PORT=8010` in `.env` and start again |
| `no configuration file provided` | Wrong folder: `cd /opt/movie_api/cinema_api` |
| Cloudflare error 1033 | The tunnel is not running. Check `docker compose logs tunnel` and the token |
| Cloudflare error 502 | The service URL is wrong. It must be `http://api:8000` |
| Domain does not open at all | Nameservers have not switched yet, see step 6 |
| Build stops with `Killed` | Not enough memory. Add swap, step 1 |

Stop the site, keeping the data: `docker compose down`

**Never add `-v`** to that command: `docker compose down -v` deletes the database.
