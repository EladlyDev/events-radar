#!/bin/bash
# Daily refresh (server cron): rebuild the site with fresh events and push it.
set -e
cd "$(dirname "$0")"
/home/ubuntu/.local/bin/apify api users/me >/dev/null 2>&1   # refreshes the hourly CLI token
export APIFY_TOKEN=$(python3 -c "import json;d=json.load(open('/home/ubuntu/.apify/auth.json'));print(d['profiles'][d['activeProfile']]['token'])")
python3 build.py
git add -A
git -c user.name="Mohamed Eladly" -c user.email="EladlyDev@users.noreply.github.com" commit -qm "Daily refresh $(date -u +%F)" || exit 0
git push -q
