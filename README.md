# Fleet Management System

Publicly visible, proprietary software. Authentication foundation; not production-ready.

Mobile-first fleet management for a company with multiple branches and departments: vehicle custody, OTP handovers, inspections, assignments, reservations, fuel, maintenance and reporting.

## Stack
Python 3.12, Django 5.2 LTS, DRF, Django templates, Bootstrap 5 (planned), vanilla JavaScript, SQLite development and MySQL production. Time zone: America/St_Lucia.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
cp .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```
Put the generated secret in .env. On Windows use `.venv\Scripts\Activate.ps1` and `Copy-Item .env.example .env`.

```bash
python manage.py check
python manage.py runserver
```

The custom user model is now configured. On a fresh development database run `python manage.py migrate`, then `python manage.py createsuperuser`. Sign in at `/login/`, change the initial password, then access `/admin/`. Run `python manage.py test` and `python manage.py makemigrations --check --dry-run`. Do not reuse a database migrated with the default Django user model.

## Structure
`config/settings/` holds environment-specific settings. `apps/` contains accounts, organisation, drivers, fleet, operations, inspections, fuel, maintenance, notifications, audit, reports and core. `templates/` and `static/` reserve frontend assets. See `docs/architecture.md` and `docs/deployment.md`.

## Licence and security
See LICENSE. Replace the copyright-holder placeholder with the legal owner's name. Public visibility does not grant an open-source licence. Never commit credentials, databases, private media or customer data. Third-party dependencies retain their licences.

## Next milestone
Organisation and scoped roles after authentication checks pass. Use feature branches and pull requests. PythonAnywhere deployment is planned, not completed.
