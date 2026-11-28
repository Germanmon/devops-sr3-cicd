# Практическое задание 3 (СР) — Введение в девопс

Веб-приложение (Flask + PostgreSQL 16) с развёртыванием через Docker Compose и CI/CD пайплайном в GitHub Actions на self-hosted раннере.

## Состав проекта
- `app/` — приложение Flask (`app.py`, `Dockerfile`, `requirements.txt`) с эндпоинтами `/`, `/health`, `/api/data` (проверка `X-API-Key`), `/api/items/count`.
- `docker-compose.yml` — запуск PostgreSQL 16 и веб-сервиса с загрузкой параметров из `.env`.
- `.github/workflows/deploy-and-test.yml` — сборка `.env` из GitHub Secrets, деплой стека, проверка согласованности БД/API/HTML и выгрузка артефактов.
