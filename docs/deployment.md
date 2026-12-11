# PythonAnywhere deployment preparation

Clone the repository, create a Python 3.12 virtual environment, install requirements-production.txt and configure .env with real credentials. Configure the WSGI application and staticfiles mapping. Do not expose private media. Verify HTTPS proxy handling, MySQL availability and backup restoration. The custom user model is configured; verify migration and authentication tests before deploying to a fresh database. No deployment has been performed.
