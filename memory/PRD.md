# PRD — Employee Documents API

## Problem statement (original)
> A employee documents upload documents application api with access control with
> employee can upload documents and view only thier and admin can view of all.
> Backend django rest api, frontend not required, Add github actions code.

## User choices
- Auth: JWT (`djangorestframework-simplejwt`)
- File storage: Azure Blob Storage (with local fallback when creds absent)
- Database: SQLite
- GitHub Actions: lint + tests on push/PR
- Replace existing FastAPI backend with Django

## Personas
- **Employee** — uploads / lists / downloads / deletes their own documents.
- **Admin** — full access across all employees' documents.

## Core requirements
- JWT auth (`/api/auth/token/`, `/api/auth/token/refresh/`)
- Registration (`/api/auth/register/`) — always creates `employee` role
- Custom user model with `role` field (`admin` | `employee`)
- Document model with `owner` FK + file field
- Object-level permission: owner or admin
- Azure Blob storage via `django-storages[azure]`
- Multipart upload + streaming download
- GitHub Actions CI (lint + tests)

## What's implemented (2026-02)
- Django project (`config`) + apps `accounts`, `documents`
- Custom `User(role)` model, JWT login/refresh, `/auth/me/`, register endpoint
- `Document` model (UUID PK, owner FK, file, metadata) + `DocumentViewSet` (CRUD + download)
- `IsOwnerOrAdmin` object-level permission class
- Azure Blob storage backend with local filesystem fallback when creds missing
- 15 pytest tests covering auth + role-based access control (all passing)
- GitHub Actions workflow (`.github/workflows/ci.yml`)
- ASGI shim (`server.py`) so the platform's `uvicorn server:app` keeps working

## Backlog / next steps (P1)
- Pagination + search/filter on `/api/documents/`
- Versioning / audit history of document changes
- Soft-delete + trash recovery
- Admin endpoint to list all employees (for `?owner=` UI)

## P2
- File-type / MIME whitelist
- Virus scan integration (e.g. ClamAV) before persisting
- Rate-limit upload endpoint
- Replace SQLite with PostgreSQL for production
