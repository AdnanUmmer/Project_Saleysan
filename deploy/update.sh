#!/usr/bin/env bash
# Pull the latest code from GitHub and restart the site. Run as root on the VPS:
#   bash /srv/saleysan/app/deploy/update.sh
set -euo pipefail
APP=/srv/saleysan/app
as_app() { sudo -u saleysan -H bash -c "cd $APP && $*"; }

as_app "git pull --ff-only"
as_app ".venv/bin/pip install -r requirements.txt -q"
as_app ".venv/bin/python manage.py migrate --noinput"
as_app ".venv/bin/python manage.py collectstatic --noinput -v 0"
chmod -R o+rX "$APP/staticfiles"
systemctl restart saleysan
echo "Updated and restarted."
