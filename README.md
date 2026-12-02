# ЛР №3 — вариант 13

Локальный запуск в Windows PowerShell (Python 3.12):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Откройте http://127.0.0.1:5000. Тесты:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Для Render: Build Command `pip install -r requirements.txt`, Start Command `gunicorn --bind 0.0.0.0:$PORT app:app`. Установить стабильную случайную переменную SECRET_KEY. Отключить автоматический деплой Render и добавить URL deploy hook в GitHub Actions secret RENDER_DEPLOY_HOOK; workflow вызывает его после тестов ветки main. Размещение и настройка аккаунтов выполняются отдельно.

CAPTCHA — учебная арифметическая проверка, не промышленная защита. Изображения приводятся к RGB и выдаются в PNG; прозрачность не сохраняется. Результаты передаются через base64 без хранения на сервере.
