# ai-support-agent-2027
study project

# AI Support Agent for Online Course Shop

Учебный проект интеллектуального агента поддержки пользователей интернет-магазина онлайн-курсов.

Агент отвечает на вопросы пользователей с помощью LLM и инструментов доступа к данным магазина.

**Выбранный способ реализации:** Б. Доступный endpoint — предоставленный преподавателем endpoint или бесплатный доступ.

## Возможности

- Обработка пользовательских запросов с помощью LLM.
- Доступ к данным магазина через инструменты агента.
- Три версии агента: Baseline, Candidate 1 и Candidate 2.
- Оценка качества на едином наборе тест-кейсов.
- Отслеживание экспериментов и регистрация моделей с помощью MLflow.
- Автоматизированный MLOps pipeline.
- Оркестрация pipeline с помощью Apache Airflow.
- REST API на FastAPI.
- Контейнеризация с помощью Docker.

## Архитектура проекта

```text
app/                    # FastAPI и логика агента
data/                   # Данные магазина
eval/                   # Набор тест-кейсов и оценка качества
pipeline/               # Этапы MLOps pipeline
dags/                   # DAG для Apache Airflow
tests/                  # Автоматические тесты
Dockerfile              # Сборка API и pipeline
Dockerfile.airflow      # Образ Airflow
docker-compose.airflow.yaml
requirements.txt
requirements-airflow.txt
register_candidate_2.py # Регистрация Candidate 2 в MLflow
project_passport.md     # Паспорт проекта
```

## Версии агента

- **Baseline** — исходная версия для сравнения.
- **Candidate 1** — первая улучшенная версия.
- **Candidate 2** — вторая улучшенная версия.

Активная версия API: `candidate_2`.

## Оценка качества и MLOps

Для оценки используется набор `eval/cases.jsonl`, содержащий 20 тест-кейсов.

MLflow применяется для отслеживания экспериментов и регистрации моделей.

Pipeline включает четыре этапа:

1. `prepare` — проверка входных данных и набора оценки.
2. `evaluate` — оценка версий агента.
3. `validate` — проверка результата относительно quality gate.
4. `publish` — регистрация Candidate 2 при успешной валидации.

Порог quality gate — **95%**. Если качество ниже порога, публикация блокируется.

В одном из локальных прогонов Candidate 2 показал 100% (20/20). В последнем запуске через Airflow результат составил 90%: quality gate не пройден, публикация заблокирована. Это демонстрирует работу механизма контроля качества.

## API

| Метод | Endpoint | Назначение |
|---|---|---|
| GET | `/health` | Проверка состояния сервиса |
| GET | `/version` | Информация о версии агента |
| POST | `/predict` | Обработка пользовательского запроса |

## Запуск API

Создать виртуальное окружение и установить зависимости:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Создать `.env` на основе примера:

```powershell
Copy-Item .env.example .env
```

Добавить в `.env` действующее значение `API_TOKEN`.

Запустить приложение:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Документация API будет доступна по адресу `http://localhost:8000/docs`.

## Запуск через Docker

Сборка образа:

```bash
docker build -t ai-support-agent:latest .
```

Запуск контейнера:

```bash
docker run --env-file .env -p 8000:8000 ai-support-agent:latest
```

## Запуск Airflow

Для запуска отдельного окружения Airflow:

```bash
docker compose -f docker-compose.airflow.yaml up -d --build
```

Веб-интерфейс Airflow:

`http://localhost:8080`

DAG: `ai_support_agent_pipeline`.

Pipeline запускается вручную из интерфейса Airflow.

## Тестирование

Автоматические тесты запускаются командой:

```bash
pytest
```

Docker smoke-test используется для проверки доступности основных API endpoints.

## Безопасность

- Секреты хранятся в `.env`.
- `.env` исключён из Git и Docker build context.
- `.env.example` содержит шаблон переменной окружения без реального токена.
- Для пользовательского сообщения предусмотрена валидация: пустые сообщения запрещены, максимальная длина — 2000 символов.

## Ограничения

Работа агента зависит от доступности внешнего LLM endpoint. При недоступности провайдера API возвращает HTTP 503.

Результаты оценки могут различаться между запусками. Публикация Candidate 2 выполняется только при прохождении quality gate.