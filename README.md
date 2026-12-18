# Todo Application (Django + PostgreSQL)

Lab Worksheet I. A single shared task list with full CRUD through the app's own pages.

## 1. Environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

(This project was created with `django-admin startproject todo_project` and
`python manage.py startapp tasks`; `tasks` is registered in `INSTALLED_APPS`.)

## 2. PostgreSQL database and user

In `psql` as the postgres superuser:

```sql
CREATE USER todo_user WITH PASSWORD 'todo_password';
CREATE DATABASE todo_db OWNER todo_user;
```

PostgreSQL 15+ restricts the `public` schema, so making `todo_user` the database
owner (as above) is what lets it create tables. If you used a different owner:

```sql
\c todo_db
GRANT ALL ON SCHEMA public TO todo_user;
```

Settings read `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` from the
environment (defaults match the values above). See `.env.example`.

## 3. Migrate and run

```bash
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ (redirects to `/tasks/`).

Optional: `python manage.py createsuperuser` to inspect data at `/admin/`.

## 4. Routes

| Name            | URL                    | Purpose                          |
|-----------------|------------------------|----------------------------------|
| `tasks:list`    | `/tasks/`              | All tasks and status             |
| `tasks:detail`  | `/tasks/<pk>/`         | One task                         |
| `tasks:create`  | `/tasks/new/`          | New task form                    |
| `tasks:update`  | `/tasks/<pk>/edit/`    | Edit form                        |
| `tasks:delete`  | `/tasks/<pk>/delete/`  | Confirm (GET) and delete (POST)  |
| `tasks:toggle`  | `/tasks/<pk>/toggle/`  | POST-only completion toggle      |

Missing tasks return HTTP 404 on detail, edit and delete.

## 5. Tests

```bash
python manage.py test
```

The test runner creates a temporary `test_todo_db`, so `todo_user` needs the
`CREATEDB` privilege: `ALTER USER todo_user CREATEDB;`

## 6. Checking persistence

```bash
python manage.py shell -c "from tasks.models import Todo; print(list(Todo.objects.values()))"
# or in psql:  \c todo_db   then   SELECT * FROM tasks_todo;
```

## Design notes

- Ordering: `Todo.Meta.ordering = ["completed", "-created_at", "-pk"]` (open tasks first,
  newest first); the list view uses the default ordering.
- `TodoForm` lists `title`, `description`, `completed` explicitly; `created_at` is excluded.
- `clean_title` rejects blank or whitespace-only titles; the 150-character limit is enforced
  server-side by the model field.
- Every POST form includes `{% csrf_token %}`.
