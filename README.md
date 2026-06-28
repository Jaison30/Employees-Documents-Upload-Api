# Employee Documents API

Django REST API for an Employee Document Management system with **role-based access
control** and **Azure Blob Storage** for file persistence.

- Employees can upload, list, download, update, and delete **only their own** documents.
- Admins can manage **all** documents across the company.
- Authentication is **JWT** (`djangorestframework-simplejwt`).
- File storage uses **Azure Blob Storage** when configured; falls back to local
  filesystem storage when Azure credentials are not set (useful for development/CI).
- Database: **SQLite** (zero configuration).
- CI: **GitHub Actions** runs linting (flake8 / black / isort), Django system checks,
  migrations, and the pytest test suite on every push and pull request.

## Project layout

```
backend/
├── config/                # Django project (settings, urls, asgi, wsgi)
├── accounts/              # Custom User model with `role` (admin | employee) + auth views
├── documents/             # Document model, viewset, permissions, serializer
├── tests/                 # pytest suite (auth + documents + access control)
├── manage.py
├── server.py              # ASGI shim used by uvicorn / supervisor
├── requirements.txt
└── pytest.ini
.github/workflows/ci.yml   # Lint + tests pipeline
```

## Endpoints

All routes are prefixed with `/api`.

### Auth
| Method | Path                          | Description                            | Auth |
| ------ | ----------------------------- | -------------------------------------- | ---- |
| POST   | `/api/auth/register/`         | Register a new employee account        | No   |
| POST   | `/api/auth/token/`            | Obtain JWT `access` + `refresh` tokens | No   |
| POST   | `/api/auth/token/refresh/`    | Rotate access token                    | No   |
| GET    | `/api/auth/me/`               | Current authenticated user             | Yes  |

### Documents
| Method | Path                                  | Who can call it                                       |
| ------ | ------------------------------------- | ----------------------------------------------------- |
| GET    | `/api/documents/`                     | Employee → own docs · Admin → all docs (`?owner=<id>` to filter) |
| POST   | `/api/documents/` (multipart)         | Any authenticated user (becomes owner)                |
| GET    | `/api/documents/<id>/`                | Owner or admin                                        |
| PATCH  | `/api/documents/<id>/`                | Owner or admin                                        |
| DELETE | `/api/documents/<id>/`                | Owner or admin                                        |
| GET    | `/api/documents/<id>/download/`       | Owner or admin (streams the file)                     |

`POST /api/documents/` accepts `multipart/form-data` with fields `title`,
`description` (optional), and `file`.

## Environment variables (`backend/.env`)

```
DJANGO_SECRET_KEY=change-me
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=*
SQLITE_NAME=db.sqlite3
CORS_ORIGINS=*

# Azure Blob Storage (leave blank to use local filesystem in /backend/media)
AZURE_ACCOUNT_NAME=
AZURE_ACCOUNT_KEY=
AZURE_CONNECTION_STRING=
AZURE_CONTAINER=documents
AZURE_URL_EXPIRY_SECS=3600

MAX_UPLOAD_SIZE=26214400      # 25 MB
```

When `AZURE_ACCOUNT_NAME` is set together with either `AZURE_ACCOUNT_KEY` or
`AZURE_CONNECTION_STRING`, all uploads go to the Azure container specified by
`AZURE_CONTAINER`. Generated `file_url` values are SAS-signed URLs that expire
after `AZURE_URL_EXPIRY_SECS` seconds.

## Local development

```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # optional admin
python manage.py runserver 0.0.0.0:8001
```

## Running tests

```bash
cd backend
pytest -q
```

## CI pipeline

`.github/workflows/ci.yml` runs on every push and pull request:

1. Install dependencies
2. `flake8`, `black --check`, `isort --check-only`
3. `python manage.py check`
4. `python manage.py migrate`
5. `pytest`
