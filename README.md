# ЛР №3 — вариант 13

Локальный запуск в Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:RECAPTCHA_SITE_KEY = 'ваш Site Key'
$env:RECAPTCHA_SECRET_KEY = 'ваш Secret Key'
.\.venv\Scripts\python.exe app.py
```

Откройте http://127.0.0.1:5000. Ключи зарегистрируйте на https://www.google.com/recaptcha/admin/create (v2 Checkbox). Разрешите локальный домен и публичный домен Render. Не добавляйте секретный ключ в репозиторий. При отсутствии ключей обработка отключена.

Тесты (ответ Google имитируется только в pytest):

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Для Render: Build Command `pip install -r requirements.txt`, Start Command `gunicorn app:app`. В Environment задайте RECAPTCHA_SITE_KEY и RECAPTCHA_SECRET_KEY. Auto-Deploy: After CI Checks Pass. Deploy Hook не требуется; существующий workflow допускает его отсутствие.

Изображения приводятся к RGB и выдаются в PNG; прозрачность не сохраняется. Результаты передаются через base64 без хранения на сервере.
