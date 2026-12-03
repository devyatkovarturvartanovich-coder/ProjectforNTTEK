# Конструктор палитр

Генератор из пяти цветов для презентаций, сайтов и иллюстраций. Можно менять стиль, копировать HEX-коды и сохранять автономную копию. [Открыть в браузере](https://htmlpreview.github.io/?https://github.com/devyatkovarturvartanovich-coder/ProjectforNTTEK/blob/486e9eb959577a24a8083fcac5ee16d15f767647/index.html)

## Запуск

Для быстрого просмотра распакуйте ZIP и откройте `index.html` двойным щелчком. Для этого достаточно браузера.

Серверная версия использует Java 21, `app.html` и `styles.css`. Из корня репозитория запустите `java src/PaletteServer.java` и откройте `http://localhost:8080`. Для такого запуска нужен JDK 21.

## Docker

```bash
docker build -t nttek-palette .
docker run --rm -p 8180:8080 nttek-palette
```

Контейнер открывается по адресу `http://localhost:8180`. В нём работает Java-сервер.

## Проверка для разработчика

Для тестов нужны JDK 21 и Node.js 24.

```bash
npm ci
npx playwright install --only-shell chromium
npm test
```

После правок разметки или CSS команда `node scripts/build.mjs` обновляет автономный `index.html`.

[Скачать отчёт Word](coursework/report.docx) · [Материалы практической работы](coursework) · [Конфигурация GitHub Actions](.github/workflows/ci.yml)
