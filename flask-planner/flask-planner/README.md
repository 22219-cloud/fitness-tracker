# Homework & Assignment Planner

Flask + MySQL + Docker project for a high-school software development class.

## Run

```bash
cd flask-planner
docker compose up --build
```

Open http://localhost:5000

## Features
- Dashboard with all assignments
- Add / edit / delete assignments
- Search by title, filter by subject
- Toggle status (Pending ↔ Completed)

## Stack
- **Backend:** Python Flask
- **DB:** MySQL 8 (persistent volume `db_data`)
- **Frontend:** HTML / CSS / JS (Jinja templates)
- **DevOps:** Docker + Docker Compose (healthcheck-gated startup ordering)

## Database

Table `assignments` is auto-created on first request:

| Field | Type |
|---|---|
| id | INT PK AUTO_INCREMENT |
| title | VARCHAR(255) |
| subject | VARCHAR(100) |
| due_date | DATE |
| estimated_hours | DECIMAL(5,2) |
| status | ENUM('Pending','Completed') |
