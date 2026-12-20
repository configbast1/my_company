#!/usr/bin/env bash
# команда збірки для Render
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
