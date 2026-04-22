# 🚀 Деплой на Render.com — покрокова інструкція

## Що тобі потрібно
- Акаунт на GitHub (безкоштовно)
- Акаунт на Render.com (безкоштовно)

---

## Крок 1 — Завантаж проєкт на GitHub

1. Відкрий **github.com** → натисни **"New repository"**
2. Назви його `budget-app`, зроби **Public**, натисни **"Create repository"**
3. У VS Code відкрий термінал (`Ctrl + \``) і виконай:

```bash
cd budget_app

git init
git add .
git commit -m "first commit"
git branch -M main
git remote add origin https://github.com/ТВІЙ_НІКНЕЙМ/budget-app.git
git push -u origin main
```

> Заміни `ТВІЙ_НІКНЕЙМ` на свій GitHub нікнейм

---

## Крок 2 — Деплой на Render

1. Відкрий **render.com** → зареєструйся через GitHub
2. Натисни **"New +"** → **"Web Service"**
3. Вибери свій репозиторій `budget-app` → натисни **"Connect"**
4. Заповни поля:
   - **Name:** `budget-app` (або будь-яка назва)
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Натисни **"Create Web Service"**

⏳ Деплой займе ~2-3 хвилини.

---

## Крок 3 — Отримай посилання

Після деплою Render дасть тобі посилання вигляду:
```
https://budget-app-xxxx.onrender.com
```

Це і є адреса — надсилай знайомим!

---

## ⚠️ Важливо про безкоштовний план

- Якщо ніхто не відкриває сайт **15+ хвилин** — він "засинає"
- При першому заході після сну буде затримка **~20-30 секунд** (це нормально)
- Дані в SQLite **зберігаються** між перезапусками ✅

---

## 🔄 Оновлення після змін у коді

```bash
git add .
git commit -m "оновлення"
git push
```

Render автоматично задеплоїть нову версію!
