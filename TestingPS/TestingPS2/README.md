# Лабораторная работа №2 <br> Интеграционное и API-тестирование
## Цель работы

Освоить тестирование REST API на примере открытого публичного сервиса: научиться строить в Postman коллекцию запросов, писать автоматические проверки и анализировать расхождения между документацией и фактическим поведением API.

## Задание:

1. Создайте в Postman коллекцию `LabAPI_<Фамилия>` с переменными окружения (`baseUrl`, `token`, `bookingId`) и папками по ресурсам: `Auth`, `Booking`, `Health`.

2. Добавьте запросы **ко всем эндпоинтам** из таблицы. Для каждого запроса напишите описание: цель, входные данные, ожидаемый результат.

3. Автоматизируйте получение токена. В запросе `POST /auth` скриптом во вкладке Tests сохраните токен в переменную окружения. В запросе создания бронирования сохраните `bookingid`.

4. Составьте и выполните тест-кейсы в каждой категории:

   - **Позитивные**: создание → получение → обновление (PUT и PATCH) → удаление → повторное получение (ожидается 404).
   - **Негативные**: неверный логин или пароль, запрос без токена и с некорректным токеном, несуществующий `id`, некорректный JSON, неверный тип данных (например, строка в `totalprice`), отсутствие обязательных полей.
   - **Граничные значения**: пустые строки, очень длинные строки (1000+ символов), `totalprice` - 0, отрицательное и очень большое число, дата `checkout` раньше `checkin`, невалидный формат даты.
   - **Коды ответов**: для каждого теста явно укажите ожидаемый код (200, 201, 400, 403/401, 404, 405, 500). По возможности вызовите разные коды.

5. Для каждого запроса добавьте во вкладку Tests минимум 3 автоматические проверки, например:

   ```javascript
   pm.test("Статус 200", () -> pm.response.to.have.status(200));
   pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
   pm.test("Есть поле bookingid", () -> pm.expect(pm.response.json()).to.have.property("bookingid"));
   ```

6. Запустите всю коллекцию через **Collection Runner** и убедитесь, что цепочка сценариев работает без ручного вмешательства (токен и `id` передаются через переменные).

7. **Фактическое и ожидаемое поведение.** Это публичное учебное API, и его реальное поведение может отличаться от документации и от «правильного» REST (нестандартные коды для ошибок, код ответа для DELETE и т. д.). Оформите таблицу расхождений:

   | № | Запрос | Ожидалось (по REST/документации) | Получено | Вывод (дефект / особенность) |
   |---|---|---|---|---|

## Выполнение

1. Создайте в Postman коллекцию `LabAPI_<Фамилия>` с переменными окружения (`baseUrl`, `token`, `bookingId`) и папками по ресурсам: `Auth`, `Booking`, `Health`.

![](img/collection.png)

![](img/environment.png)

2. Добавьте запросы **ко всем эндпоинтам** из таблицы. Для каждого запроса напишите описание: цель, входные данные, ожидаемый результат.

![](img/base_requests.png)

3. Автоматизируйте получение токена. В запросе `POST /auth` скриптом во вкладке Tests сохраните токен в переменную окружения. В запросе создания бронирования сохраните `bookingid`.

`POST /auth`
```javascript
   const response - pm.response.json();

   pm.test("Статус 200", () -> pm.response.to.have.status(200));
   pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
   pm.test("Есть поле token", () -> pm.expect(response).to.have.property("token"));

   pm.environment.set("token", response.token);
```

`POST {{baseUrl}}/booking`
```javascript
   const response - pm.response.json();

   pm.test("Статус 200", () -> pm.response.to.have.status(200));
   pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
   pm.test("Есть поле bookingid", () -> pm.expect(response).to.have.property("bookingid"));

   pm.environment.set("bookingId", response.bookingid);
```

4. Составьте и выполните тест-кейсы в каждой категории:

![](img/all_requests.png)

5. Для каждого запроса добавьте во вкладку Tests минимум 3 автоматические проверки

Ожидаемые результаты для успешных запросов приведены по документации Restful Booker (если поле и пример в документации расходятся, это отмечено в ожидаемом результате). Документация не описывает коды ошибок, поэтому для негативных и граничных случаев ожидаемые коды ответов указаны по REST и логике валидации.

### Auth

`POST {{baseUrl}}/auth` - Создание токена

Входные данные:
```json
{
  "username": "admin",
  "password": "password123"
}
```

Ожидаемый результат: `200 OK`, JSON с токеном (значение сохраняется в переменную окружения `token`).

```javascript
const response - pm.response.json();

pm.test("Статус 200", () -> pm.response.to.have.status(200));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Есть поле token", () -> pm.expect(response).to.have.property("token"));

pm.environment.set("token", response.token);
```

Негативные:

`POST {{baseUrl}}/auth` - Создание токена с неверными данными для авторизации

Входные данные:
```json
{
  "username": "default",
  "password": "default"
}
```

Ожидаемый результат: `401 Unauthorized`.

```javascript
pm.test("Статус 401", () -> pm.response.to.have.status(401));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Токен не выдан", () -> pm.expect(pm.response.text()).to.not.include("token"));
```

### Booking - позитивные

`GET {{baseUrl}}/booking` - Получить все бронирования

Входные данные: нет.

Ожидаемый результат: `200 OK`, JSON со всеми id бронирований.

```javascript
const data - pm.response.json();

pm.test("Статус 200", () -> pm.response.to.have.status(200));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Ответ - массив", () -> pm.expect(data).to.be.an("array"));
```

`POST {{baseUrl}}/booking` - Создать бронирование

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 111,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `200 OK`, JSON с созданным бронированием; id сохраняется в переменную окружения `bookingId`.

```javascript
const response - pm.response.json();

pm.test("Статус 200", () -> pm.response.to.have.status(200));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Есть поле bookingid", () -> pm.expect(response).to.have.property("bookingid"));

pm.environment.set("bookingId", response.bookingid);
```

`GET {{baseUrl}}/booking/{{bookingId}}` - Получить бронирование по id

Входные данные: нет.

Ожидаемый результат: `200 OK`, JSON с бронированием.

```javascript
const response - pm.response.json();

pm.test("Статус 200", () -> pm.response.to.have.status(200));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Есть поле totalprice", () -> pm.expect(response).to.have.property("totalprice"));
```

`PUT {{baseUrl}}/booking/{{bookingId}}` - Изменить бронирование

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 1110,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `200 OK`, JSON с обновлённым бронированием (`totalprice: 1110`).

```javascript
const response - pm.response.json();

pm.test("Статус 200", () -> pm.response.to.have.status(200));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Поле totalprice обновлено", () -> pm.expect(response.totalprice).to.eql(1110));

if (response.bookingid !-- undefined) {
    pm.environment.set("bookingId", response.bookingid);
}
```

`PATCH {{baseUrl}}/booking/{{bookingId}}` - Изменить бронирование частично

Входные данные:
```json
{
  "totalprice": 11100
}
```

Ожидаемый результат: `200 OK`, JSON с обновлённым бронированием (`totalprice: 11100`).

```javascript
const response - pm.response.json();

pm.test("Статус 200", () -> pm.response.to.have.status(200));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Поле totalprice обновлено", () -> pm.expect(response.totalprice).to.eql(11100));
```

`DELETE {{baseUrl}}/booking/{{bookingId}}` - Удалить бронирование

Входные данные: нет.

Ожидаемый результат: `201 Created`, текст `Created`.

```javascript
pm.test("Статус 201", () -> pm.response.to.have.status(201));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Тело ответа содержит Created", () -> pm.expect(pm.response.text()).to.include("Created"));
```

`GET {{baseUrl}}/booking/{{bookingId}}` - Получить бронирование по id после удаления

Входные данные: нет.

Ожидаемый результат: `404 Not Found`.

```javascript
pm.test("Статус 404", () -> pm.response.to.have.status(404));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Тело ответа содержит Not Found", () -> pm.expect(pm.response.text()).to.include("Not Found"));
```

### Booking - негативные

`PUT {{baseUrl}}/booking/{{bookingId}}` - Изменить бронирование без токена

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 1110,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `403 Forbidden`.

```javascript
pm.test("Статус 403", () -> pm.response.to.have.status(403));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Тело ответа содержит Forbidden", () -> pm.expect(pm.response.text()).to.include("Forbidden"));
```

`PUT {{baseUrl}}/booking/{{bookingId}}` - Изменить бронирование с неверным токеном

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 1110,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `403 Forbidden`.

```javascript
pm.test("Статус 403", () -> pm.response.to.have.status(403));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Тело ответа содержит Forbidden", () -> pm.expect(pm.response.text()).to.include("Forbidden"));
```

`GET {{baseUrl}}/booking/-1` - Получить бронирование по несуществующему id

Входные данные: нет.

Ожидаемый результат: `404 Not Found`.

```javascript
pm.test("Статус 404", () -> pm.response.to.have.status(404));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Тело ответа содержит Not Found", () -> pm.expect(pm.response.text()).to.include("Not Found"));
```

`POST {{baseUrl}}/booking` - Создать бронирование с некорректным json

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 111,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
```

Ожидаемый результат: `400 Bad Request`.

```javascript
pm.test("Статус 400", () -> pm.response.to.have.status(400));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Тело ответа содержит Bad Request", () -> pm.expect(pm.response.text()).to.include("Bad Request"));
```

`POST {{baseUrl}}/booking` - Создать бронирование с некорректным типом данных

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : "a",
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `400 Bad Request`.

```javascript
pm.test("Статус 400", () -> pm.response.to.have.status(400));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Бронирование не создано", () -> pm.expect(pm.response.text()).to.not.include("bookingid"));
```

`POST {{baseUrl}}/booking` - Создать бронирование без обязательных полей

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 111,
    "depositpaid" : true,
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `400 Bad Request`.

```javascript
pm.test("Статус 400", () -> pm.response.to.have.status(400));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Бронирование не создано", () -> pm.expect(pm.response.text()).to.not.include("bookingid"));
```

### Booking - граничные значения

`POST {{baseUrl}}/booking` - Создать бронирование с пустыми строками

Входные данные:
```json
{
    "firstname" : "",
    "lastname" : "",
    "totalprice" : 111,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `400 Bad Request`.

```javascript
pm.test("Статус 400", () -> pm.response.to.have.status(400));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Бронирование не создано", () -> pm.expect(pm.response.text()).to.not.include("bookingid"));
```

`POST {{baseUrl}}/booking` - Создать бронирование с длинными строками

Входные данные: `firstname` - `{{longName}}` (1001 символ, Pre-request Script: `pm.variables.set("longName", "a".repeat(1001));`):
```json
{
    "firstname" : "{{longName}}",
    "lastname" : "Brown",
    "totalprice" : 111,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `400 Bad Request`.

```javascript
pm.test("Статус 400", () -> pm.response.to.have.status(400));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Бронирование не создано", () -> pm.expect(pm.response.text()).to.not.include("bookingid"));
```

`POST {{baseUrl}}/booking` - Создать бронирование с totalprice-0

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 0,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `200 OK`, JSON с бронированием (`totalprice: 0`).

```javascript
const response - pm.response.json();

pm.test("Статус 200", () -> pm.response.to.have.status(200));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("totalprice - 0", () -> pm.expect(response.booking.totalprice).to.eql(0));
```

`POST {{baseUrl}}/booking` - Создать бронирование с totalprice отрицательное

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : -1,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `400 Bad Request`.

```javascript
pm.test("Статус 400", () -> pm.response.to.have.status(400));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Бронирование не создано", () -> pm.expect(pm.response.text()).to.not.include("bookingid"));
```

`POST {{baseUrl}}/booking` - Создать бронирование с totalprice большое

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 10000000000000000,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `400 Bad Request`.

```javascript
pm.test("Статус 400", () -> pm.response.to.have.status(400));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Бронирование не создано", () -> pm.expect(pm.response.text()).to.not.include("bookingid"));
```

`POST {{baseUrl}}/booking` - Создать бронирование, где checkout раньше checkin

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 111,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2019-01-01",
        "checkout" : "2018-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `400 Bad Request`.

```javascript
pm.test("Статус 400", () -> pm.response.to.have.status(400));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Бронирование не создано", () -> pm.expect(pm.response.text()).to.not.include("bookingid"));
```

`POST {{baseUrl}}/booking` - Создать бронирование с невалидным форматом даты

Входные данные:
```json
{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 111,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "30-01-2018",
        "checkout" : "30-01-2019"
    },
    "additionalneeds" : "Breakfast"
}
```

Ожидаемый результат: `400 Bad Request`.

```javascript
pm.test("Статус 400", () -> pm.response.to.have.status(400));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Бронирование не создано", () -> pm.expect(pm.response.text()).to.not.include("bookingid"));
```

### Health

`GET {{baseUrl}}/ping` - Пинг эндпоинта

Входные данные: нет.

Ожидаемый результат: `201 Created`, текст `Created`.

```javascript
pm.test("Статус 201", () -> pm.response.to.have.status(201));
pm.test("Время ответа < 2000 мс", () -> pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Тело ответа содержит Created", () -> pm.expect(pm.response.text()).to.include("Created"));
```

6. Запустите всю коллекцию через **Collection Runner** и убедитесь, что цепочка сценариев работает без ручного вмешательства (токен и `id` передаются через переменные).

![](img/run.png)

7. **Фактическое и ожидаемое поведение.** Это публичное учебное API, и его реальное поведение может отличаться от документации и от «правильного» REST (нестандартные коды для ошибок, код ответа для DELETE и т. д.). Оформите таблицу расхождений:

К дефектам отнесены случаи, где поведение API противоречит документации либо базовым правилам REST/HTTP. Остальные случаи отмечены как особенности, поскольку документация не задаёт соответствующих ограничений, несмотря на недостатки валидации API.

   | № | Запрос | Ожидалось (по REST/документации) | Получено | Вывод (дефект / особенность) |
   |---|---|---|---|---|
   | 1 | `POST /auth` с неверными данными (`default` / `default`) | `401 Unauthorized` | `200 OK`, `{"reason":"Bad credentials"}` | Дефект: неверные учётные данные возвращают код успеха вместо `401` |
   | 2 | `POST /booking` с `totalprice: "a"` | `400 Bad Request` | `200 OK`, бронирование создано с `totalprice: null` | Дефект: нет проверки типа, строка сохраняется как `null` |
   | 3 | `POST /booking` без обязательного поля `bookingdates` | `400 Bad Request` | `500 Internal Server Error`, текст `Internal Server Error` | Дефект: ошибка сервера вместо ошибки валидации |
   | 4 | `POST /booking` с пустыми строками `firstname` и `lastname` | `400 Bad Request` | `200 OK`, бронирование создано с пустыми `firstname` и `lastname` | Особенность: недостаточная валидация |
   | 5 | `POST /booking` с `firstname` длиной 1001 символ | `400 Bad Request` | `200 OK`, `firstname` сохранён целиком (1001 символ) | Особенность: недостаточная валидация |
   | 6 | `POST /booking` с `totalprice: -1` | `400 Bad Request` | `200 OK`, сохранено `totalprice: -1` | Особенность: недостаточная валидация |
   | 7 | `POST /booking` с `totalprice: 10000000000000000` | `400 Bad Request` | `200 OK`, сохранено `10000000000000000` | Особенность: недостаточная валидация |
   | 8 | `POST /booking`, где `checkout` раньше `checkin` (`2018-01-01` против `2019-01-01`) | `400 Bad Request` | `200 OK`, даты сохранены как есть | Особенность: недостаточная валидация |
   | 9 | `POST /booking` с датами `30-01-2018` и `30-01-2019` | `400 Bad Request` | `200 OK`, сохранено `0NaN-aN-aN` | Дефект: недостаточная валидация: некорректные даты искажаются и сохраняются |

## Вывод

В ходе лабораторной работы было освоено тестирование REST API на примере открытого публичного сервиса: было выполнено построение в Postman коллекции запросов, написание автоматических проверок и анализ расхождений между документацией и фактическим поведением API.

Прогон запросов в Collection Runner отработал успешно. В результате его работы были выявлены как особенности учебного API, так и его дефекты.