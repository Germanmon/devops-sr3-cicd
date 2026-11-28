# DevOps СР-3: Full-Stack CI/CD с GitHub Actions и Self-Hosted Runner

Учебный проект для Практического задания 3 (СР) по дисциплине «Введение в девопс» (РТУ МИРЭА).

## Стек
- **Web-приложение:** Python 3.12 + Flask + Gunicorn (`/`, `/health`, `/api/data`, `/api/items/count`)
- **База данных:** PostgreSQL 16 (`postgres:16-alpine`)
- **Оркестрация:** Docker Compose (`docker-compose.yml`)
- **CI/CD:** GitHub Actions на `self-hosted` раннере (`.github/workflows/deploy-and-test.yml`)

## Реализованные критерии (10/10)
1. **Self-Hosted Runner:** регистрация, статус Online, `runs-on: self-hosted`.
2. **Docker Compose:** автоматическая сборка, `docker compose up -d`, проверка `docker compose ps`.
3. **Secrets и Artifacts:** передача секретов в `.env`, публикация артефактов (`artifacts/.env` без значений секретов, `test-report.md`, `deployment-logs.txt`, `docker-ps.txt`, `docker-images.txt`).
4. **Тестирование:** проверка `/health`, `/api/data` и сверка количества и содержимого записей напрямую из PostgreSQL с веб-API и веб-интерфейсом.
