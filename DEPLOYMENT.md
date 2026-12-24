# GitHub Pages: проверка и выпуск

Это автономная статика: `npm ci --ignore-scripts`, `npm test`, `npm run build` → `dist/`. Нужен свежий Node.js 24 LTS. При локальном запуске пользуйтесь HTTP-сервером, а не `file://`. Относительные пути сборки сохраняют работу из подкаталога `/<repository>/`. Приложение не требует паролей, ключей, серверной базы или токенов. `noindex` намеренный; не открывайте индексацию до замены демонстрационных данных.

## Включение

1. В отдельном публичном репозитории с основной веткой `main` разместите исходники и lock-файл после аудита (не добавляйте `node_modules/`, чужие фотографии без лицензии или `.env`).
2. В **Settings → Pages → Build and deployment → Source** выберите **GitHub Actions**. Для нового репозитория администратор также может настроить source через `gh api --method POST repos/OWNER/REPOSITORY/pages -f build_type=workflow`. Если Pages уже существуют, используйте PUT вместо POST; сначала проверьте настройки. Не заменяйте чужую историю или существующий сайт.
3. Проверка при PR или push включает `npm ci`, аудит npm с порогом high, unit-тесты и production build. Только выпуск на `main` может загрузить `dist/` в GitHub Pages. В **Actions → Validate and deploy demo** доступны журналы. При необходимости нажмите Run workflow после активации Pages. Проверьте зелёный статус задания `publish`, реальный URL в окружении `github-pages` и работу после перезагрузки страницы.
4. По умолчанию у workflow нет разрешений. Проверка имеет `contents: read`; публикация получает только `pages: write` и `id-token: write`. Секреты в репозитории не нужны; официальные действия зафиксированы полными SHA. Проверяйте изменение SHA в PR Dependabot по официальному релизу, не включайте безусловный автомёрдж.

GitHub Pages не даёт статическому проекту произвольно задать HTTP-заголовки безопасности. Не переносите в эти демонстрации реальные персональные данные и формы с серверной обработкой без отдельного аудита. MD, исходники и скриншоты в репозитории не должны попадать в web-артефакт без необходимости.

Документация: [публикация через custom workflow](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages), [выбор источника](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

CI устанавливает три браузерных движка из lock-файла Playwright, запускает проектные E2E-тесты на проверенном dist и только затем передаёт этот dist на Pages. Локально после сборки: `npx --no-install playwright install --with-deps chromium firefox webkit`, затем `npm run test:e2e`.
