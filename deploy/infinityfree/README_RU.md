# Деплой: сайт на InfinityFree, расчёты на Render

InfinityFree отдаёт только статические файлы и PHP, Python там не запускается. Поэтому схема из двух частей
(DECISIONS #68):

- **Render** (render.com, бесплатно) — Python-сервер `app.py`: все расчёты (API). Он же сам отдаёт и полный сайт.
- **InfinityFree** — «витрина»: готовые файлы сайта из `frontend/dist/`; за цифрами они ходят на Render.

Бесплатный Render «засыпает» через 15 минут без посетителей: первое открытие после паузы ждёт 30–60 секунд,
дальше всё быстро.

## Шаг 1. Сервер на Render

1. Зайдите на https://render.com, войдите через GitHub.
2. **New → Blueprint** → выберите репозиторий `Pension-Fund-Evaluator-GGG-`, ветку `main`.
   Render прочитает файл `render.yaml` из репозитория и создаст сервис `pension-fund-evaluator`.
3. Когда спросит переменную **PFE_CORS_ORIGINS**, пока оставьте пустой (заполните на шаге 3).
4. Дождитесь статуса **Live** (первая сборка 3–5 минут). Скопируйте адрес сервиса, например
   `https://pension-fund-evaluator.onrender.com`.
5. Проверьте: откройте `<адрес>/api/meta` — должен открыться текст в фигурных скобках (JSON).
   А по самому адресу уже работает полный сайт.

## Шаг 2. Папка для InfinityFree

Если адрес Render отличается от `https://pension-fund-evaluator.onrender.com`, соберите папку заново
(в корне проекта):

```powershell
.\.venv\Scripts\python.exe scripts\build_infinityfree.py --api https://ВАШ-АДРЕС.onrender.com
```

Получится:

- `deploy/infinityfree/htdocs/` — всё, что загружается на InfinityFree;
- `deploy/infinityfree/pfe-infinityfree.zip` — то же самое одним архивом.

Адрес можно поменять и позже без пересборки: одна строка в файле `htdocs/config.js` на сервере.

## Шаг 3. Загрузка на InfinityFree

1. В панели InfinityFree создайте аккаунт хостинга и сайт, например `pfe.infinityfreeapp.com`.
2. Откройте **File Manager** (или FTP) → папку **`htdocs`**. Удалите оттуда файл `index2.html`
   (заглушка InfinityFree).
3. Загрузите в `htdocs` **содержимое** папки `deploy/infinityfree/htdocs/` (не саму папку):
   `index.html`, `config.js`, `favicon.svg`, `.htaccess`, папки `assets/` и `logos/`.
   Можно загрузить `pfe-infinityfree.zip` и распаковать его в `htdocs` (Upload → Extract).
   Файл `.htaccess` скрытый: проверьте, что он тоже загрузился.
4. Вернитесь в Render → сервис → **Environment** → `PFE_CORS_ORIGINS` = адрес вашего сайта на InfinityFree
   в двух вариантах через запятую, без `/` в конце:
   `https://pfe.infinityfreeapp.com,http://pfe.infinityfreeapp.com`
   Сохраните — Render перезапустит сервис.
5. Откройте сайт на InfinityFree, пройдите опрос. Если цифры не появляются — см. ниже.

## Если что-то не работает

- **Пустые экраны / «Could not load»** — Render спит: подождите минуту и обновите страницу.
- **Ошибка CORS в консоли браузера (F12)** — адрес сайта в `PFE_CORS_ORIGINS` не совпадает с адресом в строке
  браузера (http/https, `www.`). Добавьте точный вариант через запятую.
- **Старый вид сайта** — Ctrl+F5 или режим инкогнито.
- **Обновили сайт** — `git pull`, снова `scripts\build_infinityfree.py --api …` и загрузите `htdocs` заново;
  Render обновляется сам после пуша в `main`.

Сайт ничего не сохраняет и не собирает: данные, которые вводит посетитель, уходят только в расчёт на Render
и нигде не хранятся.
