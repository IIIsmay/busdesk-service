# 🚌 BusDesk — Service Desk для автобусного парка

Backend сервис-деск системы для обработки заявок по телематическому оборудованию автобусов.

## 🚀 Стек
- Python 3.11
- FastAPI
- PostgreSQL
- SQLAlchemy 2.0
- Alembic
- Docker

## 🔐 Возможности
- JWT авторизация
- Роли пользователей (ADMIN / DISPATCHER / MECHANIC)
- Workflow заявок
- SLA дедлайны
- Аудит изменений (ticket_events)

## 🧱 Архитектура
- api
- services
- repositories
- models
- schemas

## 🐳 Запуск

```bash
docker compose up --build
