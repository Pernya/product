# Legacy Telegram Bot Prototype

Эта папка содержит ранний прототип, который работал по схеме:

`Telegram long polling -> OpenAI API -> GitHub`

Он **не является** активным production-контуром для текущего vault.

Актуальная архитектура:

- ingress: `Scripts/n8n`
- локальное выполнение и очереди: `Scripts/automation`
- `Scripts/capture` оставлен только как legacy local-mode reference
- описание: `Технический продакт-менеджмент/90 Сервисные материалы/05 Архитектура Capture для Obsidian.md`

Почему прототип оставлен:

- как reference для старой логики
- как запасной вариант для быстрых экспериментов
- его env-шаблон тоже переведён в legacy: `Scripts/telegram_bot/.env.legacy.example`

Почему он не используется как основной путь:

- завязан на платный OpenAI API
- использует polling вместо `n8n + webhook`
- не встроен в новый lifecycle `raw -> enriched -> filed`
