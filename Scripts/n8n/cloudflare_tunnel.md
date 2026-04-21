# Cloudflare Tunnel для n8n

Используй это как fallback, если приоритетный путь `A/AAAA + Caddy` не подходит или нет возможности пробросить `80/443`.

## Что нужно в Cloudflare

1. Домен `pernyaev.ru` должен обслуживаться в Cloudflare DNS.
2. В Zero Trust создать tunnel.
3. Для tunnel настроить public hostname:
   - hostname: `n8n.pernyaev.ru`
   - service: `http://n8n:5678`
4. Скопировать tunnel token.

## Что добавить в `.env`

```env
CF_TUNNEL_TOKEN=replace-with-cloudflare-tunnel-token
```

## Как запустить

```bash
cd /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/n8n
docker compose -f docker-compose.yml -f docker-compose.cloudflare.yml up -d
```

После запуска проверь:

```bash
cd /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/n8n
./check_public_endpoint.sh
```

## Важная граница

- Для public hostname должен работать именно Cloudflare routing.
- Если одновременно используешь direct `A` record на твой IP и Cloudflare tunnel на тот же hostname, публичный маршрут должен быть один. Иначе ты будешь отлаживать DNS-конфликт, а не `n8n`.
