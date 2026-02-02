# 🚀 Quick Start Guide

## Самый быстрый способ запустить проект

### Через Docker (3 команды):

```bash
# 1. Создать .env и добавить API ключ
echo "ANTHROPIC_API_KEY=sk-ant-ваш-ключ-здесь" > .env

# 2. Запустить
docker-compose up --build

# 3. Открыть http://localhost:8000/docs
```

### Локально (для разработки):

```bash
# 1. Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# 2. Установить зависимости
pip install -r requirements.txt

# 3. Создать .env
echo "ANTHROPIC_API_KEY=sk-ant-ваш-ключ-здесь" > .env

# 4. Запустить
chmod +x run.sh
./run.sh
# или просто:
python -m uvicorn api.main:app --reload
```

## Тестирование API

### Через Swagger UI:
Откройте http://localhost:8000/docs

### Через curl:

```bash
# Пример 1: Список продуктов
curl -X POST http://localhost:8000/api/v1/agent/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Покажи все продукты"}'

# Пример 2: Статистика
curl -X POST http://localhost:8000/api/v1/agent/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Какая средняя цена?"}'

# Пример 3: Добавить продукт
curl -X POST http://localhost:8000/api/v1/agent/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Добавь Мышку за 1500 рублей в категорию Электроника"}'
```

## Запуск тестов

```bash
# Все тесты
pytest tests/ -v

# Конкретный модуль
pytest tests/test_mcp_server.py -v
```

## Где взять API ключ?

1. Зарегистрируйтесь на https://console.anthropic.com/
2. Перейдите в API Keys
3. Создайте новый ключ
4. Скопируйте и добавьте в `.env`

## Структура запросов к агенту

Агент понимает естественный язык на русском и английском:

- "Покажи все продукты" 
- "Какая средняя цена продуктов?"
- "Добавь новый продукт: [название], цена [число], категория [категория]"
- "Посчитай скидку [процент]% на товар с ID [число]"
- "Какие категории есть?"
- "Сколько товаров в наличии?"

## Troubleshooting

**Проблема:** Ошибка при установке зависимостей
```bash
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

**Проблема:** Docker контейнер не стартует
```bash
docker-compose down -v
docker-compose up --build --force-recreate
```

**Проблема:** "Agent not initialized"
- Проверьте, что ANTHROPIC_API_KEY корректный в .env
- Проверьте логи: `docker-compose logs`

---

**Готово! Проект должен работать 🎉**
