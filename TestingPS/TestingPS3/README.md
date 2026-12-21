# Лабораторная работа № 3
## «Автоматизация UI-тестов и построение CI/CD-пайплайна с блокирующими quality gates»

Освоить UI-автоматизацию, паттерны проектирования тестов, встраивание тестов в пайплайн непрерывной интеграции и настройку блокирующих quality gates, при которых падение тестов останавливает сборку и релиз.

---

## Задание

### Часть 1. UI-автоматизация

Дано веб-приложение - интернет-магазин (https://github.com/Sajid788/edgistify-Assignment) Можно взять код за основу (с нуля проект не нужно создавать, можно найти готовый проект в интернете. Используете код либо для frontend или для backend разработчика)

**Требуется:**

1. Написать E2E-тесты на Playwright или Selenium для сценариев:
   - регистрация пользователя;
   - вход в систему;
   - поиск товара;
   - добавление товара в корзину;
   - оформление заказа;
   - выход из системы.
   - (можно написать тесты и для других частей функциональности приложения)

---

### Часть 2. Пирамида тестирования

**Требуется:**

1. Построить пирамиду тестирования для данного приложения.
2. Обосновать распределение: сколько unit-, integration- и E2E-тестов и почему.

---

#### Часть 3. Требуется

**Создать CI-конфигурацию:**

- GitHub Actions: `.github/workflows/ci.yml`;
- или GitLab CI: `.gitlab-ci.yml`.

**Настроить триггеры тестирования:**

- **Unit-тесты + lint** - запускаются при каждом коммите/пуше и pull request. «При каждом сохранении» в CI напрямую не реализуется: для локального сохранения допускается настроить pre-commit-хук, который запускает быстрые unit-тесты и линтер. В CI обязательный запуск - на каждый `push` и `pull_request`.


**Настроить quality gates:**

- пайплайн падает, если coverage < 80%;
- пайплайн падает при критических уязвимостях от bandit/safety;
- падение unit/integration/E2E блокирует следующие стадии;
- в настройках репозитория включить **branch protection**: обязательные проверки CI должны быть зелёными перед merge в `main`.

**Публиковать отчёты и артефакты:**

- coverage-отчёт;
- отчёты pytest/Playwright;
- badge статуса пайплайна в `README.md`.

## Выполнение

### Часть 1. UI-автоматизация

Для e2e-автоматизации использован Playwright. Тесты построены на паттерне Page Object Model. 

**Структура тестов:**

```
tests/
├── components/
│   └── Navbar.ts              
├── pages/
│   ├── SignupPage.ts          
│   ├── LoginPage.ts           
│   ├── ProductsPage.ts        
│   ├── CartPage.ts            
│   ├── CheckoutPage.ts        
│   └── PlacedOrderPage.ts     
├── fixtures/
│   └── test.ts                
├── utils/
│   └── api.ts                 
└── e2e/
    ├── registration.spec.ts
    ├── login.spec.ts
    ├── product-search.spec.ts
    ├── cart.spec.ts
    ├── checkout.spec.ts
    └── logout.spec.ts
```

**Реализованные сценарии:**

| № | Сценарий | Спецификация | Page Object'ы | Что проверяется |
|---|---|---|---|---|
| 1 | Регистрация пользователя | `tests/e2e/registration.spec.ts` | `SignupPage` | открытие `/signup`, заполнение формы, сообщение `Signup successful`, редирект на `/login` |
| 2 | Вход в систему | `tests/e2e/login.spec.ts` | `LoginPage`, `ProductsPage`, `Navbar` | вход с валидными данными, сообщение `Login successful`, переход на `/`, заголовок каталога, кнопка `Logout`, наличие токена в `localStorage` |
| 3 | Поиск товара | `tests/e2e/product-search.spec.ts` | `ProductsPage` | список товаров из API, ввод названия в поиск, остаётся одна карточка с нужным заголовком |
| 4 | Добавление товара в корзину | `tests/e2e/cart.spec.ts` | `LoginPage`, `ProductsPage`, `CartPage`, `Navbar` | вход, добавление товара, сообщение `Added to cart`, переход в корзину, товар и кнопка `Proceed to Checkout` отображаются |
| 5 | Оформление заказа | `tests/e2e/checkout.spec.ts` | `LoginPage`, `ProductsPage`, `CartPage`, `CheckoutPage`, `PlacedOrderPage`, `Navbar` | добавление товара, переход в корзину, заполнение адреса доставки, `Place Order`, сообщение `Order Placed Successfully!`, URL `/placed`, товар в заказе |
| 6 | Выход из системы | `tests/e2e/logout.spec.ts` | `LoginPage`, `Navbar`, `ProductsPage` | вход, нажатие `Logout`, редирект на `/login`, ссылка `Login` видна, токен удалён из `localStorage` |

**Page Object Model:**

Каждый Page Object инкапсулирует локаторы и действия над своей страницей, а тест содержит только шаги пользователя и проверки. Тесты не обращаются к CSS-селекторам напрямую, поэтому при изменении вёрстки достаточно поправить соответствующий класс в `tests/pages/`.

**Фикстуры:**

В `tests/fixtures/test.ts` базовый `test` Playwright расширен: каждый тест автоматически получает готовые Page Object'ы (`signupPage`, `loginPage`, `productsPage`, `cartPage`, `checkoutPage`, `placedOrderPage`, `navbar`) и `testUser`. Пользователь создаётся через API с уникальным email, поэтому тесты не зависят от данных предыдущих прогонов. Товары для сценариев также запрашиваются через API (`getProducts`).

**Прогон e2e тестов:**

![](img/e2e_tests_run.png)

### Часть 2. Пирамида тестирования

![](img/testing_pyramid.png)

**Unit-тесты - 65%**

**Что проверяют:** отдельные модули бэкенда (middleware авторизации, контроллеры, валидацию моделей) и чистые функции фронтенда (фильтрация поиска, расчёт суммы) изолированно, с моками.

**Почему это самый многочисленный уровень:**
- самые быстрые и стабильные: не зависят от базы данных, сети и браузера;
- дают точную диагностику - сразу видно, какая функция или ветка сломалась;
- позволяют дёшево проверить множество граничных случаев: отсутствие или невалидность токена, дубликат email, неверный пароль, пустой заказ и другие;
- формируют основу покрытия кода.

**Integration-тесты - 25%**

**Что проверяют:** взаимодействие API с базой данных на реальных HTTP-запросах - регистрация, вход, товары, корзина, заказы, доступ с токеном и без.

**Почему занимают среднее положение:**
- медленнее unit-тестов, но стабильнее E2E и не требуют браузера;
- ловят ошибки, которые не видны на моках: неверные маршруты, проблемы сохранения данных и авторизации, несоответствие ответов API ожиданиям;
- охватывают ограниченный набор эндпоинтов, поэтому уступают по объёму unit-тестам, но превосходят E2E.

**E2E-тесты - 10%**

**Что проверяют:** сквозные пользовательские сценарии в реальном браузере - регистрация, вход, поиск товара, добавление в корзину, оформление заказа, выход.

**Почему это самый малочисленный уровень:**
- самые медленные и дорогие: требуют запуска браузера, фронтенда, бэкенда и базы данных;
- менее стабильны: зависят от сети, окружения и задержек интерфейса;
- дают мало покрытия кода и показывают только факт падения сценария, а не его причину;
- их задача - подтвердить работоспособность критических путей целиком, поэтому здесь только обязательные сценарии из задания, без дублирования проверок нижних уровней.

### Часть 3. CI/CD-пайплайн и блокирующие quality gates

**CI-система:** GitHub Actions, 

**Конфигурация:**

```
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:

jobs:
  lint:
    name: Lint
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: frontend
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: 22
      - run: npm ci
      - run: npm run lint

  security:
    name: Security audit (critical)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: 22
      - name: Backend audit
        working-directory: backend
        run: |
          npm ci
          npm audit --audit-level=critical
      - name: Frontend audit
        working-directory: frontend
        run: |
          npm ci
          npm audit --audit-level=critical

  unit:
    name: Unit tests
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: backend
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: 22
      - run: npm ci
      - name: Run unit tests with coverage gate (>= 80%)
        run: npm run test:coverage
      - name: Upload coverage report
        if: always()
        uses: actions/upload-artifact@v7
        with:
          name: backend-coverage
          path: backend/coverage/
          retention-days: 14

  integration:
    name: Integration tests
    needs: [unit]
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: backend
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: 22
      - run: npm ci
      - name: Run integration tests (Supertest + mongodb-memory-server)
        run: npm run test:integration

  e2e:
    name: E2E (Playwright)
    needs: [lint, security, unit, integration]
    runs-on: ubuntu-latest
    services:
      mongodb:
        image: mongo:7
        ports:
          - 27017:27017
    env:
      MONGO_URI: mongodb://127.0.0.1:27017/edgistify
      PORT: 5000
      JWT_SECRET: ci-test-jwt-secret
      VITE_API_URL: http://localhost:5000/api
      BASE_URL: http://127.0.0.1:5173
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: 22
      - name: Install dependencies
        run: |
          npm ci --prefix backend
          npm ci --prefix frontend
          npm ci
      - name: Install Playwright browser
        run: npx playwright install --with-deps chromium
      - name: Seed database
        run: npm run seed --prefix backend
      - name: Start backend
        working-directory: backend
        run: |
          nohup node index.js > ../backend.log 2>&1 &
      - name: Start frontend
        working-directory: frontend
        run: |
          nohup npm run dev -- --host 127.0.0.1 --port 5173 --strictPort > ../frontend.log 2>&1 &
      - name: Wait for servers
        run: |
          for i in $(seq 1 30); do
            if curl -sf http://127.0.0.1:5000/api/products > /dev/null && curl -sf http://127.0.0.1:5173 > /dev/null; then
              echo "Servers are ready"
              exit 0
            fi
            sleep 2
          done
          echo "Servers did not start in time"
          cat backend.log || true
          cat frontend.log || true
          exit 1
      - name: Run E2E tests
        run: npm run test:e2e
      - name: Upload Playwright report
        if: always()
        uses: actions/upload-artifact@v7
        with:
          name: playwright-report
          path: playwright-report/
          retention-days: 14
      - name: Upload test results
        if: always()
        uses: actions/upload-artifact@v7
        with:
          name: playwright-test-results
          path: test-results/
          retention-days: 14
      - name: Upload server logs
        if: always()
        uses: actions/upload-artifact@v7
        with:
          name: server-logs
          path: |
            backend.log
            frontend.log
          retention-days: 14

  build:
    name: Build
    needs: [e2e]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: 22
      - name: Build frontend
        working-directory: frontend
        run: |
          npm ci
          npm run build
      - name: Upload frontend build
        uses: actions/upload-artifact@v7
        with:
          name: frontend-dist
          path: frontend/dist/
          retention-days: 14

```

**Триггеры:** 

Пайплайн CI запускается:
- на `push` в ветку `main`;
- на `pull_request` в ветку `main`;
- вручную через `workflow_dispatch`.

Быстрые проверки (`Lint`, `Security audit (critical)`, `Unit tests`) запускаются на каждый `push` и `pull_request`; при их успешном прохождении выполняются следующие стадии - `Integration tests`, `E2E (Playwright)` и `Build`.

**Стадии пайплайна:**

| Job | Название в UI | `needs` |
|---|---|---|
| `lint` | Lint | - |
| `security` | Security audit (critical) | - |
| `unit` | Unit tests | - |
| `integration` | Integration tests | `unit` |
| `e2e` | E2E (Playwright) | `lint`, `security`, `unit`, `integration` |
| `build` | Build | `e2e` |


**Схема:**

![](img/ci_scheme.png)

**Порог покрытия:**

В `backend/jest.config.js` задан порог 80% по statements, branches, functions и lines.

Job связаны через needs: падение unit-теста останавливает Integration tests, E2E (Playwright) и Build - они получают статус skipped.

![](img/unit_tests_fail.png)

![](img/unit_tests_fail_80_threshold.png)

**Проверка критических уязвимостей:**

В пакете tar@6.2.1 обнаружены критические уязвимости, поэтому пайплайн падает.

![](img/critical_vulnerability.png)

**Badge:**

В корневом `README.md` добавлен badge CI, который динамически показывает актуальный статус сборки:

![](img/badge.png)

## Вывод

В ходе лабораторной работы были освоены UI-автоматизация, паттерны проектирования тестов, встраивание тестов в пайплайн непрерывной интеграции и настройка блокирующих quality gates, при которых падение тестов останавливает сборку и релиз.

При каждом изменении кода тесты, линтер и аудит безопасности запускаются автоматически без ручного вмешательства.  

Настроенные quality gates блокируют попадание в ветку main кода с низким тестовым покрытием, критическими уязвимостями или упавшими тестами, а зависимости между задачами останавливают выполнение пайплайна при сбое любого этапа, не допуская запуска сборки. 

В результате автоматизация значительно ускоряет получение обратной связи и делает процесс релизов стабильным и предсказуемым.

## Контрольные вопросы

### 1. Что такое пирамида тестирования и почему она важна?

**Пирамида тестирования** - это концепция распределения автоматизированных тестов по уровням в зависимости от их скорости, стоимости поддержки и охвата системы.

- **Основание пирамиды (Unit-тесты):** самый многочисленный слой. Проверяют отдельные функции и классы в изоляции. Выполняются за миллисекунды и дешевы в поддержке.
- **Середина пирамиды (Integration-тесты):** проверяют взаимодействие между модулями, базами данных и внешними API. Их меньше, чем юнит-тестов, так как они работают медленнее.
- **Вершина пирамиды (E2E):** самый малочисленный слой. Имитируют действия реального пользователя в браузере или приложении. Они самые медленные и дорогие в написании.

Соблюдение пропорций пирамиды позволяет получать быструю обратную связь об ошибках, не перегружая CI/CD-пайплайн долгими проверками и снижая затраты на поддержку тестовой базы.

### 2. Какие паттерны автоматизации UI вы знаете?

- **Page Object Model:** инкапсулирует структуру конкретной веб-страницы (локаторы элементов и методы взаимодействия с ними) в отдельный класс. Это отделяет логику тестов от деталей верстки и упрощает поддержку при изменении UI.
- **Page Element / Component:** развитие POM, при котором в отдельные объекты выносятся не целые страницы, а переиспользуемые компоненты интерфейса (например, шапка сайта, модальное окно, форма авторизации).
- **Screenplay Pattern:** объектно-ориентированный подход, фокусирующийся на ролях пользователей (Actors), их целях и действиях (Tasks), вместо привязки к страницам. Подходит для сложных бизнес-сценариев.
- **Fluent Interface:** прием, при котором методы Page Object возвращают объект следующей или текущей страницы, позволяя выстраивать читаемые цепочки действий (например, `loginPage.enterLogin().enterPassword().submit()`).
- **Data-Driven Testing:** разделение тестовой логики и тестовых данных для прогона одного сценария на разных наборах значений.

### 3. Что такое quality gates и зачем они нужны?

**Quality gates** - это набор автоматизированных критериев и правил в CI/CD-пайплайне, которые код должен успешно пройти, чтобы перейти на следующий этап разработки, попасть в основную ветку или отправиться в релиз.

Quality gates выступают автоматическим барьером, который исключает человеческий фактор, не допускает деградации кодовой базы и предотвращает попадание заведомо нерабочего или небезопасного кода в продакшн.

### 4. Почему unit-тесты запускаются на каждый коммит, integration - после сборки, а E2E - перед релизом?

Такое разделение продиктовано балансом между скоростью обратной связи и затратами вычислительных ресурсов:

- **Unit-тесты (на каждый коммит):** не требуют поднятия серверов, баз данных или браузеров - они работают прямо в памяти за секунды. Запуск на каждый коммит позволяет разработчику мгновенно узнать о сломанной логике и исправить её до отправки кода на ревью.
- **Integration-тесты (после сборки):** для проверки связки компонентов (например, бэкенда с БД или микросервисов) нужно скомпилировать приложение и поднять тестовое окружение. Это занимает больше времени и ресурсов, поэтому их логично запускать только после того, как код успешно собрался и прошёл быстрые юнит-проверки.
- **E2E-тесты (перед релизом):** требуют развертывания полноценного стенда, запуска реального браузера (например, Playwright) и прогона сквозных пользовательских сценариев. Они самые долгие и ресурсоёмкие, поэтому их ставят финальным барьером перед релизом, чтобы убедиться в работоспособности всего продукта целиком.

В текущем пайплайне сначала параллельно проходят быстрые проверки (`Unit tests`, `Lint`, `Security audit`), затем `Integration tests`, после них - ресурсоёмкие `E2E (Playwright)` на локальном сервере разработки, и только в самом конце выполняется финальная сборка `Build`. Такой порядок экономит ресурсы при сбоях на ранних этапах и гарантирует, что релизный артефакт собирается только из полностью проверенного кода.