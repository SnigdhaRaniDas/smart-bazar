# Launching Smart Bazar

The simplest way to put Smart Bazar online is one small Linux server (a VPS) running Docker.
Everything (database, app, daily price collector) starts with one command.

## What you need

* A VPS with **2 GB RAM or more** (the free photo recognizer needs about 1 GB) and 20 GB disk.
  Any provider works; pick one with a data centre near Bangladesh (e.g. Singapore) for speed.
* A domain name (optional at first, needed for HTTPS and the phone camera; browsers only
  allow the camera and location on `https://` sites).

## 1. Install Docker on the server

Follow Docker's official guide for your server's Linux (Ubuntu: "Install Docker Engine on
Ubuntu"). Check with `docker compose version`.

## 2. Get the code and settings

```bash
git clone https://github.com/SnigdhaRaniDas/smart-bazar.git
cd smart-bazar
cp .env.example .env
nano .env        # set a long random POSTGRES_PASSWORD and your PUBLIC_URL
```

## 3. Start it

```bash
docker compose up -d --build
docker compose logs -f app        # wait for "Application startup complete"
```

The app is now on port 8000. The database tables are created automatically, and the
`collector` service fetches TCB prices every day at 2 PM Dhaka time (`COLLECT_HOUR`).

To load prices straight away instead of waiting until 2 PM:

```bash
docker compose exec app python -m app.collector.run tcb
```

## 4. HTTPS with your domain

Point your domain's A record at the server's IP, then put Caddy in front of the app. Caddy
gets and renews the HTTPS certificate on its own. A minimal `Caddyfile`:

```
smartbazar.example.com {
    reverse_proxy localhost:8000
}
```

## Everyday tasks

| Task | Command |
|---|---|
| Update to the newest code | `git pull && docker compose up -d --build` (migrations run on start) |
| See collector logs | `docker compose logs -f collector` |
| Import prices from a CSV | `docker compose cp prices.csv app:/tmp/ && docker compose exec app python -m app.collector.run csv /tmp/prices.csv --market karwan-bazar` |
| Train the photo model | `docker compose exec app python -m app.vision.train`, then `docker compose restart app` |
| Back up the database | `docker compose exec db pg_dump -U smartbazar smartbazar > backup.sql` |

## Before you invite real users

* Load real prices and run `python -m app.collector.run clear-sample` so no sample prices remain.
* Check the market locations in `backend/app/catalog.py` on a map.
* Check the seasons and tips in `backend/app/knowledge.py` with someone who knows the bazar.
* Test the photo recognizer on real photos (about 20 per item) and train it.
* Set up a daily database backup.
