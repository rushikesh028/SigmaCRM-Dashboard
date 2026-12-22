# SigmaCRM
https://sigmacrm-dashboard.onrender.com

Professional CRM built with Python, Django, Bootstrap 5, Chart.js and MySQL (SQLite for local demo).

## Features

- **Dashboard** — Live KPIs, leads over time, source breakdown, deals by stage, activities & tasks
- **Leads** — Full CRUD, search, filter by status/source/assignee, pagination, detail page with notes & activity log
- **Deals** — Kanban pipeline (New → In Progress → Proposal → Negotiation → Won/Lost) with drag-and-drop stage updates
- **Contacts** — CRUD + search
- **Tasks** — Assignment, priorities, due dates, overdue tracking, complete toggle
- **Reports** — Conversion, revenue, sources, funnel, monthly sales, employee performance (Chart.js)
- **Users** — Admin-only user management, roles (Admin / Employee)
- **Auth** — Django session auth, CSRF, role-based access

## Quick Start (SQLite — recommended for first run)

```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # or use seeded admin/admin123 after seed
python manage.py runserver
```

Open http://127.0.0.1:8000/

**Demo logins (after seeding):**
- Admin: `admin` / `admin123`
- Employee: `employee` / `employee123`

### Seed sample data

```bash
python manage.py shell < seed_data.py
# or run the seed script once (see below)
```

## MySQL (production)

1. Create database:
   ```sql
   CREATE DATABASE sigmacrm CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

2. Set environment variables (or export before run):
   ```bash
   export USE_MYSQL=True
   export MYSQL_DATABASE=database
   export MYSQL_USER=root
   export MYSQL_PASSWORD=yourpassword
   export MYSQL_HOST=127.0.0.1
   export MYSQL_PORT=3306
   ```

3. Install system deps (Ubuntu):
   ```bash
   sudo apt-get install default-libmysqlclient-dev pkg-config build-essential
   pip install mysqlclient
   ```

4. Migrate and run:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## Project structure

```
sigmacrm/
  manage.py
  config/          # settings, urls, wsgi
  crm/             # models, views, forms, admin, urls
  templates/       # Django templates
  static/css|js    # styles and app JS
  requirements.txt
  README.md
```

## Default roles

- **Admin** — full access including Users menu
- **Employee** — all CRM modules except user management

## License

MIT — use freely for learning and production.


## CRM core upgrade

This release extends the existing Django project with organization/team foundations, role profiles, lead ownership scoping, a transactional lead-conversion workflow, and configurable lead automations. Existing records are migrated into a `Default Organization`.

### Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Visit `http://127.0.0.1:8000/`. Manage users, organization membership, teams and roles through `/admin/`.

### Roles
Available roles: Organization Admin, Sales Manager, Sales Executive, Marketing Manager, Marketing Executive and Viewer. Admin/managers see organization leads; individual executives see assigned leads; Viewer is read-only. The existing legacy Employee role remains supported. The primary lead, contact, deal and task views are filtered to the user's organization.

### Lead conversion
Open a lead and select **Convert Lead**. The service creates or reuses a company and contact using organization-scoped matching, optionally creates a deal, and records conversion time and user in a database transaction.

### Automation
Open **Automation** from the sidebar. Rules support lead-created and lead-status-changed triggers, optional source/status conditions, assignment, status change, follow-up task creation, notification records and execution history. Rules execute synchronously in the web request. Celery/Redis scheduling, external email/WhatsApp delivery, CSV/Excel import workflows and FastAPI ingestion endpoints are not part of this core upgrade.

### Deployment
Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False` and `DJANGO_ALLOWED_HOSTS` before production deployment. SQLite remains the default for local use.
