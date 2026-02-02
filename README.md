# AI Agent with MCP Integration

Тестовое задание: AI Engineer разработчик (Стажёр/Junior)

## 📋 Описание

AI-агент с MCP интеграцией, который использует:
- **Claude API** (Anthropic) для обработки запросов
- **LangGraph** для агентного workflow
- **FastMCP** для MCP сервера управления продуктами
- **FastAPI** для REST API
- **Docker** для контейнеризации

## 🏗 Архитектура

```
┌─────────────────────────────────────────────┐
│           Docker Container                   │
│                                              │
│  ┌────────────────────────────────────┐    │
│  │        FastAPI App                  │    │
│  │  POST /api/v1/agent/query          │    │
│  └────────────────┬───────────────────┘    │
│                   │                          │
│                   ▼                          │
│  ┌────────────────────────────────────┐    │
│  │      LangGraph Agent               │    │
│  │  - Анализирует запрос              │    │
│  │  - Выбирает tools                  │    │
│  │  - Вызывает tools                  │    │
│  │  - Формирует ответ                 │    │
│  └────┬───────────────────┬───────────┘    │
│       │                   │                  │
│       ▼                   ▼                  │
│  ┌─────────┐    ┌──────────────────────┐   │
│  │ Custom  │    │   MCP Server (stdio)  │   │
│  │ Tools   │    │  - list_products      │   │
│  │         │    │  - get_product        │   │
│  │         │    │  - add_product        │   │
│  │         │    │  - get_statistics     │   │
│  └─────────┘    └──────────────────────┘   │
│                                              │
└─────────────────────────────────────────────┘
```

## 🎯 Реализованные функции

### ✅ Часть 1: MCP Сервер (35%)

- [x] FastMCP с декораторами `@mcp.tool`
- [x] 4 инструмента:
  - `list_products` - получение списка продуктов с фильтром по категории
  - `get_product` - поиск продукта по ID
  - `add_product` - добавление нового продукта
  - `get_statistics` - статистика (кол-во, средняя цена, категории)
- [x] Работа через stdio
- [x] Обработка ошибок (ValueError если продукт не найден)
- [x] Type hints и docstrings

### ✅ Часть 2: LangGraph Агент (35%)

- [x] Подключение к MCP серверу
- [x] Использование tools из MCP
- [x] Кастомные tools:
  - `calculator` - калькулятор для вычислений
  - `format_price` - форматирование цены со скидкой
  - `format_product_list` - форматирование списка продуктов
- [x] Интеграция с Claude API (не мок!)

### ✅ Часть 3: FastAPI + Docker (30%)

- [x] POST `/api/v1/agent/query` - основной endpoint
- [x] GET `/health` - проверка здоровья
- [x] GET `/api/v1/tools` - список всех tools
- [x] Dockerfile
- [x] docker-compose.yml
- [x] Минимум 3 теста

### ✅ Дополнительно (Should Have)

- [x] Чистая архитектура (разделение на модули)
- [x] Type hints + docstrings везде
- [x] .gitignore
- [x] README с инструкцией

## 📦 Структура проекта

```
ai-agent-mcp-project/
├── api/
│   ├── __init__.py
│   └── main.py              # FastAPI приложение
├── agent/
│   ├── __init__.py
│   ├── langgraph_agent.py   # LangGraph агент
│   └── custom_tools.py      # Кастомные tools
├── mcp_server/
│   ├── __init__.py
│   ├── server.py            # MCP сервер
│   └── products.json        # База данных продуктов
├── tests/
│   ├── __init__.py
│   ├── test_mcp_server.py   # Тесты MCP сервера
│   ├── test_agent.py        # Тесты агента
│   └── test_api.py          # Тесты API
├── .env.example             # Пример .env файла
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 🚀 Установка и запуск

### Вариант 1: Docker Compose (рекомендуется)

1. **Клонируйте проект и перейдите в директорию:**
```bash
cd ai-agent-mcp-project
```

2. **Создайте файл `.env` из примера:**
```bash
cp .env.example .env
```

3. **Добавьте ваш Anthropic API ключ в `.env`:**
```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

4. **Запустите через Docker Compose:**
```bash
docker-compose up --build
```

5. **API будет доступен по адресу:**
- Swagger UI: http://localhost:8000/docs
- Основной endpoint: http://localhost:8000/api/v1/agent/query

### Вариант 2: Локально

1. **Создайте виртуальное окружение:**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

2. **Установите зависимости:**
```bash
pip install -r requirements.txt
```

3. **Создайте файл `.env` и добавьте API ключ:**
```bash
cp .env.example .env
# Отредактируйте .env и добавьте ваш ANTHROPIC_API_KEY
```

4. **Запустите сервер:**
```bash
python -m uvicorn api.main:app --reload
```

## 🧪 Тестирование

### Запуск всех тестов:
```bash
pytest tests/ -v
```

### Запуск конкретного теста:
```bash
pytest tests/test_mcp_server.py -v
pytest tests/test_agent.py -v
pytest tests/test_api.py -v
```

### Тест через curl:

**1. Список всех продуктов:**
```bash
curl -X POST http://localhost:8000/api/v1/agent/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Покажи все продукты в категории Электроника"}'
```

**2. Средняя цена:**
```bash
curl -X POST http://localhost:8000/api/v1/agent/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Какая средняя цена продуктов?"}'
```

**3. Добавление продукта:**
```bash
curl -X POST http://localhost:8000/api/v1/agent/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Добавь новый продукт: Мышка, цена 1500, категория Электроника"}'
```

**4. Расчет скидки:**
```bash
curl -X POST http://localhost:8000/api/v1/agent/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Посчитай скидку 15% на товар с ID 1"}'
```

## 📝 Примеры использования

### Python:
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/agent/query",
    json={"query": "Покажи все продукты"}
)
print(response.json())
```

### JavaScript:
```javascript
fetch('http://localhost:8000/api/v1/agent/query', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({query: 'Покажи все продукты'})
})
.then(res => res.json())
.then(data => console.log(data));
```

## 🛠 API Endpoints

### POST /api/v1/agent/query
Обработка запроса через AI агента

**Request:**
```json
{
  "query": "Покажи все продукты в категории Электроника"
}
```

**Response:**
```json
{
  "response": "В категории Электроника найдено 4 продукта: ...",
  "success": true
}
```

### GET /health
Проверка состояния сервиса

**Response:**
```json
{
  "status": "healthy",
  "agent_ready": true
}
```

### GET /api/v1/tools
Список доступных инструментов

**Response:**
```json
{
  "custom_tools": [...],
  "mcp_tools": [...]
}
```

## 🔧 Технологический стек

- **Python 3.11+**
- **FastAPI** - веб-фреймворк
- **LangGraph** - агентный workflow
- **Claude API** (Anthropic) - LLM
- **FastMCP** - MCP сервер
- **Docker** & **Docker Compose** - контейнеризация
- **Pytest** - тестирование

## 📊 Критерии оценки

### Обязательные (Must Have): 70 баллов
- [x] MCP Сервер (25 баллов)
- [x] LangGraph Агент (25 баллов)
- [x] FastAPI + Docker (20 баллов)

### Дополнительные (Should Have): 20 баллов
- [x] Чистая архитектура (6 баллов)
- [x] Type hints + docstrings (5 баллов)
- [x] .gitignore (4 баллов)

### Тесты и документация: 10 баллов
- [x] Минимум 3 теста (6 баллов)
- [x] README с инструкцией (4 баллов)

## ⚠️ Troubleshooting

### Ошибка "ANTHROPIC_API_KEY environment variable is required"
- Убедитесь, что файл `.env` создан и содержит валидный API ключ
- Проверьте, что `.env` находится в корневой директории проекта

### Docker контейнер не запускается
```bash
docker-compose down
docker-compose up --build --force-recreate
```

### Ошибки при установке зависимостей
```bash
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

## 📄 Лицензия

Этот проект создан для тестового задания.

## 👨‍💻 Автор

AI Engineer Test Task Implementation

---

**Готов к использованию! 🚀**
