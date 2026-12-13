# Тестування LOQ Market (lab07)

## Запуск тестів

Команди нижче призначені для PowerShell у корені репозиторію `C:\lab7\lab07`.

Одноразове створення середовища та встановлення залежностей:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Запустити весь набір тестів із переліком кожного тесту:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Запустити лише unit-тести валідаторів або integration-тести API:

```powershell
.\.venv\Scripts\python.exe -m pytest -v tests/test_validators.py
.\.venv\Scripts\python.exe -m pytest -v tests/test_api.py
```

Запустити повний набір разом зі звітом покриття для `app.py`:

```powershell
.\.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing
```

## Unit-тести — `tests/test_validators.py`

Тут перевіряються чисті функції валідації та парсингу без HTTP-запитів і без звернення до постійної бази даних. Параметризовані рядки враховано як окремі тест-кейси.

| Функція або сценарій | Кількість кейсів | Що перевіряється |
| --- | ---: | --- |
| `is_int` | 7 | Цілі числа, великі значення, `bool`, `float`, `None` і рядки |
| `is_number` | 9 | Скінченні числа, від’ємні значення, дуже великі числа, `bool`, рядки, `inf` і `nan` |
| `is_valid_email` | 8 | Коректний email, обрізання пробілів, порожнє/відсутнє значення, неправильний формат і гранична довжина |
| `parse_optional_nonnegative_float` | 9 | Порожні значення, коректні числа, від’ємне значення, нечисловий ввід, `inf`, `nan` і переповнення |
| `parse_optional_positive_int` | 10 | Додатні цілі числа, порожні значення, нуль, від’ємні, дробові та некоректні значення |
| `parse_pagination_values` | 8 | Типові параметри сторінки та межі/помилки `page` і `per_page` |
| `validate_order_payload` — межі кількості | 6 | Додатна кількість та відхилення нуля, від’ємного, дробового, `bool` і відсутнього значення |
| `validate_product_payload` — значення за замовчуванням | 1 | Обрізання рядків, округлення ціни, запас за замовчуванням і відсутня категорія |
| `validate_product_payload` — межі ціни | 6 | Нульова ціна та відхилення від’ємних, нескінченних, `nan`, надвеликих і булевих значень |
| `validate_product_payload` — межі запасу | 6 | Нульовий і додатний запас; відхилення від’ємного, дробового, `bool` і відсутнього значення |
| `validate_feedback_payload` | 1 | Нормалізація коректного відгуку та відхилення порожніх полів і неправильного email |
| **Разом** | **71** | |

## Integration-тести — `tests/test_api.py`

Тести працюють через Flask test client і fixture `client`, яка створює окрему тимчасову SQLite-базу для кожного тесту.

| Тест | Тип | Що перевіряється |
| --- | --- | --- |
| `test_get_products_empty_v1` | Позитивний | Порожній список товарів і заголовок версії API v1 |
| `test_create_product_v1` | Позитивний | Створення товару, тіло відповіді, ID і заголовок `Location` |
| `test_create_then_get_product_v1` | Позитивний | Створення товару та отримання його за ID |
| `test_update_and_delete_product_v1` | Позитивний | Повне оновлення та видалення товару |
| `test_create_then_get_order_v1` | Позитивний | Створення замовлення, розрахунок суми та отримання замовлення |
| `test_create_and_get_feedback_v1` | Позитивний | Створення відгуку й отримання списку відгуків |
| `test_get_products_v2_search_and_pagination` | Позитивний | Пошук товарів, версія API v2 і метадані пагінації |
| `test_create_product_v1_rejects_invalid_price` | Негативний | HTTP 400 для від’ємної ціни |
| `test_create_product_v1_rejects_malformed_json` | Негативний | HTTP 400 для некоректного JSON |
| `test_create_product_v1_rejects_non_json_content_type` | Негативний | HTTP 400, якщо запит не має JSON Content-Type |
| `test_get_product_v1_returns_404_for_missing_product` | Негативний | HTTP 404 для неіснуючого товару |
| `test_update_product_v1_returns_404_for_missing_product` | Негативний | HTTP 404 під час оновлення неіснуючого товару |
| `test_create_order_v1_returns_404_for_missing_product` | Негативний | HTTP 404 для замовлення з неіснуючим товаром |
| `test_create_order_v1_rejects_quantity_above_stock` | Крайовий | HTTP 400, коли кількість у замовленні перевищує залишок |
| `test_create_feedback_v1_rejects_invalid_email` | Негативний | HTTP 400 для неправильного email у відгуку |
| **Разом** | **7 позитивних, 8 негативних/крайових** | **15 integration-кейсів** |

## Результати останнього запуску

- `pytest -v`: **86 passed** (71 unit + 15 integration).
- `pytest --cov=app --cov-report=term-missing`: **86 passed**; покриття `app.py` — **66%** (80 statements, 27 не виконано).
- Середовище запуску: Python 3.13.15, pytest 9.2.0, pytest-cov 7.1.0.

## Скриншоти результатів

Повний прогін тестів:

![Повний прогін pytest: 86 passed](lab-reports/screenshots/pytest-v.png)

Звіт покриття:

![Coverage для app.py: 66%, 86 passed](lab-reports/screenshots/pytest-coverage.png)

Текстовий вивід команд також збережено у [`pytest-v.txt`](lab-reports/screenshots/pytest-v.txt) та [`pytest-coverage.txt`](lab-reports/screenshots/pytest-coverage.txt).

## Висновок

Усі наявні unit- та integration-тести проходять. Негативні перевірки підтверджують, що API відхиляє некоректні дані й повертає очікувані статуси для неіснуючих ресурсів. Coverage-команда вимірює саме `app.py`; загальне покриття маршрутів і модулів застосунку цим числом не описується.
