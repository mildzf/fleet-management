# Fleet Management System

Publicly visible, proprietary software. Initial scaffold only; not production-ready.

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

The root URL returns 404 intentionally. **Do not migrate or create a superuser until the custom User model is implemented and AUTH_USER_MODEL configured.**

## Structure
`config/settings/` holds environment-specific settings. `apps/` contains accounts, organisation, drivers, fleet, operations, inspections, fuel, maintenance, notifications, audit, reports and core. `templates/` and `static/` reserve frontend assets. See `docs/architecture.md` and `docs/deployment.md`.

## Licence and security
See LICENSE. Replace the copyright-holder placeholder with the legal owner's name. Public visibility does not grant an open-source licence. Never commit credentials, databases, private media or customer data. Third-party dependencies retain their licences.

## Next milestone
Custom user model, authentication, initial migrations and tests. Use feature branches and pull requests. PythonAnywhere deployment is planned, not completed.
