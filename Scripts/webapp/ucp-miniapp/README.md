# UCP Telegram WebApp

Статический read-only webapp для открытия базы знаний UCP из Telegram.

## Обновить экспорт

```bash
python3 Scripts/automation/ucp_webapp_export.py --output Scripts/webapp/ucp-miniapp
```

## Локальная проверка

```bash
python3 -m http.server 4173 --directory Scripts/webapp/ucp-miniapp
open http://127.0.0.1:4173
```

## Telegram

Telegram WebApp-кнопка требует публичный `https://` URL. После деплоя укажите его в `Scripts/automation/.env`:

```env
UCP_WEBAPP_URL=https://your-domain.example
```

После этого меню повторения сможет показывать кнопку открытия webapp.

## Безопасность

Этот слой только читает статический экспорт. Он не имеет API для записи в Obsidian. Если публикуете в интернет, защищайте доступ на уровне хостинга/reverse proxy; клиентская парольная форма не считается настоящей защитой.
