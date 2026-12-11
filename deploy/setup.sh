#!/usr/bin/env bash
# One-time setup of the Saleysan website on a fresh Ubuntu VPS (e.g. Hostinger VPS, Ubuntu 22.04/24.04).
# Run as root:
#   bash setup.sh yourdomain.com you@example.com
#   bash setup.sh                      # no domain yet: serves the site on the server's IP over http
# Safe to run again: it skips what is already done.
# Shared-server friendly: it only adds its own nginx site and service; it never touches the firewall,
# other nginx sites or other apps (gunicorn listens on a private socket, not a port).
set -euo pipefail

DOMAIN="${1:-}"
LE_EMAIL="${2:-}"
REPO="${REPO:-https://github.com/AdnanUmmer/Project_Saleysan.git}"
BRANCH="${BRANCH:-main}"
ROOT=/srv/saleysan
APP=$ROOT/app
APP_USER=saleysan

[ "$(id -u)" -eq 0 ] || { echo "Run this as root (or with sudo)."; exit 1; }

say() { printf '\n\033[1;34m==> %s\033[0m\n' "$*"; }
as_app() { sudo -u "$APP_USER" -H bash -c "cd $APP && $*"; }

say "Installing system packages"
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y python3 python3-venv python3-pip git nginx certbot python3-certbot-nginx

say "Creating the app user and folders"
id "$APP_USER" >/dev/null 2>&1 || useradd --system --create-home --home-dir "$ROOT" --shell /bin/bash "$APP_USER"
usermod -aG www-data "$APP_USER"
chmod 755 "$ROOT"

say "Getting the code"
if [ -d "$APP/.git" ]; then
  as_app "git fetch origin && git checkout $BRANCH && git pull --ff-only origin $BRANCH"
else
  sudo -u "$APP_USER" -H git clone --branch "$BRANCH" "$REPO" "$APP"
fi

say "Python environment"
[ -d "$APP/.venv" ] || as_app "python3 -m venv .venv"
as_app ".venv/bin/pip install --upgrade pip -q && .venv/bin/pip install -r requirements.txt -q && .venv/bin/pip install 'gunicorn>=23' -q"

SERVER_IP="$(hostname -I | awk '{print $1}')"
HOSTS="$SERVER_IP"
ORIGINS="http://$SERVER_IP"
CERT_DOMAINS=()
if [ -n "$DOMAIN" ]; then
  HOSTS="$DOMAIN,$HOSTS"; ORIGINS="https://$DOMAIN,http://$DOMAIN,$ORIGINS"; CERT_DOMAINS=(-d "$DOMAIN")
  if getent hosts "www.$DOMAIN" >/dev/null; then
    HOSTS="www.$DOMAIN,$HOSTS"; ORIGINS="https://www.$DOMAIN,$ORIGINS"; CERT_DOMAINS+=(-d "www.$DOMAIN")
  fi
fi

say "Settings file (.env)"
if [ ! -f "$APP/.env" ]; then
  SECRET="$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')"
  cat > "$APP/.env" <<EOF
DJANGO_DEBUG=0
DJANGO_SECRET_KEY=$SECRET
DJANGO_ALLOWED_HOSTS=$HOSTS
DJANGO_CSRF_TRUSTED_ORIGINS=$ORIGINS
DJANGO_HTTPS=0
EOF
  chown "$APP_USER":"$APP_USER" "$APP/.env"; chmod 600 "$APP/.env"
  echo "Created $APP/.env"
else
  sed -i "s|^DJANGO_ALLOWED_HOSTS=.*|DJANGO_ALLOWED_HOSTS=$HOSTS|; s|^DJANGO_CSRF_TRUSTED_ORIGINS=.*|DJANGO_CSRF_TRUSTED_ORIGINS=$ORIGINS|" "$APP/.env"
  echo "Kept existing .env (updated host names)"
fi

say "Database, static files and starter content"
as_app "mkdir -p media && .venv/bin/python manage.py migrate --noinput && .venv/bin/python manage.py collectstatic --noinput -v 0 && .venv/bin/python manage.py seed_content"
chmod -R g+rwX,o+rX "$APP/media" "$APP/staticfiles"
chmod 755 "$APP"

say "Web server"
install -m 644 "$APP/deploy/saleysan.service" /etc/systemd/system/saleysan.service
systemctl daemon-reload
systemctl enable --now saleysan
systemctl restart saleysan

# With a domain, answer only for the domain so other sites keep the bare IP; without one, use the IP.
if [ -n "$DOMAIN" ]; then NAMES="$DOMAIN"; for d in "${CERT_DOMAINS[@]}"; do [ "$d" = "-d" ] || [ "$d" = "$DOMAIN" ] || NAMES="$NAMES $d"; done; else NAMES="$SERVER_IP"; fi
sed "s|DOMAIN_NAMES|$NAMES|" "$APP/deploy/nginx.conf" > /etc/nginx/sites-available/saleysan
ln -sf /etc/nginx/sites-available/saleysan /etc/nginx/sites-enabled/saleysan
nginx -t
systemctl reload nginx


if [ -n "$DOMAIN" ]; then
  say "HTTPS certificate for ${CERT_DOMAINS[*]}"
  if [ -n "$LE_EMAIL" ]; then ACCOUNT=(-m "$LE_EMAIL"); else ACCOUNT=(--register-unsafely-without-email); fi
  if certbot --nginx --non-interactive --agree-tos --redirect "${ACCOUNT[@]}" "${CERT_DOMAINS[@]}"; then
    sed -i "s|^DJANGO_HTTPS=.*|DJANGO_HTTPS=1|" "$APP/.env"
    systemctl restart saleysan
  else
    echo "Certificate failed. Check that the domain's DNS A record points to $SERVER_IP, then run:"
    echo "  certbot --nginx --redirect ${CERT_DOMAINS[*]}"
  fi
fi

say "Done"
if [ -n "$DOMAIN" ]; then echo "Site:  http://$DOMAIN  (https once the certificate is issued)"; fi
echo "Site:  http://$SERVER_IP"
echo
echo "Create your admin login now:"
echo "  sudo -u $APP_USER -H bash -c 'cd $APP && .venv/bin/python manage.py createsuperuser'"
