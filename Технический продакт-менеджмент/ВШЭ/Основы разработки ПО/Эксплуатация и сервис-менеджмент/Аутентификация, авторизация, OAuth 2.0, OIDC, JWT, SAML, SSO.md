---
title: 46 Аутентификация, авторизация, OAuth 2.0, OIDC, JWT, SAML, SSO
kind: security
module: Эксплуатация и сервис-менеджмент
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- Домашнее задание №8 18.04.2026 - модель угроз
- Модель угроз - Задание.docx
- 'roadmap: Enterprise Architecture и безопасность'
source_origin: Central University
source_unit: HW08
depends_on:
- 04 Архитектура API и интеграций - REST, GraphQL, gRPC
- 41 Моделирование угроз для веб-сервиса
related:
- 47 Комплаенс и требования - GDPR, HIPAA, SOC 2
- 42 Release, smoke tests, load tests и incident response
- 09.2 Integration patterns - API Gateway, брокеры, event-driven и enterprise integrations
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- security
- auth
- oauth
- oidc
- jwt
- saml
- sso
- software-engineering
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Эксплуатация и сервис-менеджмент
review_interval_days: 0
completion_state_auto: not-started
---

# 46 Аутентификация, авторизация, OAuth 2.0, OIDC, JWT, SAML, SSO

> [!summary]
> Identity-слой почти всегда оказывается в центре продуктовых и архитектурных рисков. Техпродакту нужно уметь различать аутентификацию и авторизацию, понимать, когда нужен OAuth 2.0 или OIDC, чем SAML отличается от OIDC, где JWT полезен, а где опасен, и как эти решения влияют на B2B-интеграции, админские сценарии и модель угроз.

## Схема identity flow

```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "User /\nservice" as Subject
rectangle "Authentication:\npassword / passkey /\nSSO / IdP" as AuthN
rectangle "Identity token /\nclaims" as Token
rectangle "Authorization:\nroles / scopes /\npolicies" as AuthZ
rectangle "API /\nresource" as Resource
rectangle "Protocols:\nOAuth2 / OIDC /\nSAML / JWT" as Protocols

Subject --> AuthN
AuthN --> Token
Token --> AuthZ
AuthZ --> Resource
Protocols --> AuthN
Protocols --> Token
Protocols --> AuthZ
@enduml
```

## Базовые понятия
### Аутентификация
Ответ на вопрос: `кто ты?`

Примеры:
- пароль;
- magic link;
- OTP;
- passkey;
- SSO через корпоративного провайдера;
- токен доступа.

### Авторизация
Ответ на вопрос: `что тебе можно?`

Примеры:
- пользователь может читать только свои документы;
- админ может управлять ролями;
- support-агент может просматривать, но не удалять;
- сервис A может вызывать только часть API сервиса B.

### Identity vs access
Identity говорит, как мы узнаём субъекта. Access control говорит, какие действия доступны этому субъекту в конкретном контексте.

## Что обязательно различать
### Session-based auth
После логина сервер хранит состояние сессии, а клиент отправляет cookie.

Подходит, когда:
- web-first продукт;
- один домен;
- сервер сам контролирует сессии;
- нужна простая logout semantics.

Риски:
- CSRF;
- неправильные cookie flags;
- сложнее масштабировать без общего session store.

### Token-based auth
Клиент хранит токен и прикладывает его к запросу.

Подходит, когда:
- много клиентов и API;
- есть mobile и SPA;
- нужны service-to-service вызовы;
- используется внешний identity provider.

Риски:
- leakage токена;
- долгоживущие токены;
- слабый revoke story;
- путаница между access и refresh token.

## JWT: что это и чего это не значит
JWT — это формат токена, а не полноценная система безопасности.

JWT удобен, потому что:
- несёт claims;
- может быть self-contained;
- часто используется в OAuth/OIDC экосистеме;
- легко прокидывается в сервисы.

Но JWT опасен, если:
- положили туда слишком много чувствительных данных;
- выдали слишком длинный lifetime;
- не продумали ротацию ключей;
- система не умеет revoke;
- команда решила, что “раз токен подписан, можно не проверять контекст”.

### Что должен спросить PM
- какой lifetime у access token;
- где живёт refresh token;
- есть ли key rotation;
- как делается logout и revoke;
- можно ли ограничить scope;
- кто owner identity-provider integration.

## OAuth 2.0
OAuth 2.0 отвечает на вопрос: как делегировать доступ к ресурсу без передачи пароля.

Примеры:
- пользователь логинится через Google;
- приложение получает доступ к календарю;
- внутренний сервис вызывает другой сервис по client credentials.

Важно:
OAuth 2.0 сам по себе не говорит, кто пользователь. Он про delegated authorization.

### Основные акторы
- resource owner;
- client;
- authorization server;
- resource server.

### Основные grant-подходы, которые важно знать PM
#### Authorization Code + PKCE
Основной безопасный сценарий для web/mobile.

Использовать почти всегда, когда:
- есть пользовательский логин;
- нужен SPA/mobile/web client;
- есть внешний IdP.

#### Client Credentials
Для machine-to-machine.

Использовать, когда:
- сервис вызывает сервис;
- нет интерактивного пользователя;
- доступ ограничен scopes.

### Что PM должен фиксировать в требованиях
- какие scopes вообще нужны;
- какие клиенты считаются доверенными;
- какие redirect URI допустимы;
- кто владелец consent screen и third-party app registration;
- какие сервисы имеют право на machine-to-machine integration.

## OpenID Connect
OIDC — это слой поверх OAuth 2.0, который добавляет identity.

Именно OIDC даёт:
- `id_token`;
- стандартизированные claims о пользователе;
- понятный login flow для современных приложений.

Если задача звучит как “корпоративный логин”, “social login”, “единый вход в веб и мобилку”, то чаще всего нужен OIDC, а не “просто OAuth”.

## SAML и SSO
### SSO
Single Sign-On — пользователь логинится один раз и получает доступ к нескольким системам.

### SAML
Старый, но всё ещё очень живой enterprise-протокол для SSO.

Часто встречается в B2B:
- крупные корпорации;
- внутренние порталы;
- legacy enterprise stack;
- требования ИБ и централизованного контроля.

### Когда B2B-продукту нужен SAML
- продаёшь в enterprise;
- клиент хочет подключить корпоративный IdP;
- у клиента есть Okta, Azure AD, ADFS, Keycloak или похожий провайдер;
- важен zero-password onboarding через corporate identity.

### Когда скорее выбрать OIDC
- modern SaaS;
- web/mobile-first продукт;
- нужна лучшая developer ergonomics;
- меньше legacy-ограничений.

## RBAC, ABAC и policy layer
### RBAC
Role-based access control:
- admin;
- editor;
- viewer;
- support.

Хорошо работает, когда:
- набор ролей устойчив;
- права можно описать дискретно;
- продукт зрелый, но не слишком сложный по политикам доступа.

### ABAC
Attribute-based access control:
- право зависит от атрибутов пользователя, ресурса, времени, региона, риска, контекста.

Нужно, когда:
- B2B multi-tenant;
- разные юниты и иерархии компании;
- чувствительные данные;
- сложные compliance-требования.

### Что важно для техпродакта
Чем богаче access model, тем сильнее надо думать про:
- auditability;
- explainability решения “почему доступ запрещён”;
- админский интерфейс управления политиками;
- тестирование прав.

## Типичные ошибки
- путать аутентификацию и авторизацию;
- использовать JWT как excuse не строить revoke и rotation;
- хранить токены небезопасно в браузере;
- выдавать слишком широкие scopes;
- делать один “super-admin” без журналирования;
- проектировать B2B without SSO, а потом больно встраивать enterprise-клиентов;
- не учитывать service-to-service auth.

## Identity как часть модели угроз
В `HW08` система опросов требует авторизации пользователей и удалённого администрирования. Это сразу порождает угрозы:
- credential stuffing;
- кража сессии или токена;
- незащищённый SSH/admin access;
- privilege escalation;
- доступ разработчиков в прод без ограничений;
- отсутствие audit trail.

Поэтому identity-слой должен проектироваться как часть security boundary, а не как “форма входа”.

## Практический чек-лист для PM
- кто субъект доступа: end user, admin, support, internal service, partner app;
- какие сценарии логина нужны: local, social, enterprise SSO;
- какой протокол нужен: session, OIDC, OAuth2, SAML;
- где нужна machine-to-machine auth;
- как устроены роли и политики доступа;
- какие действия требуют step-up auth;
- какие события идут в audit log;
- как устроены revoke, logout, key rotation;
- какие клиенты и сегменты требуют SSO из коробки.

## Связанные заметки
- [[41 Моделирование угроз для веб-сервиса]]
- [[47 Комплаенс и требования - GDPR, HIPAA, SOC 2]]
- [[04 Архитектура API и интеграций - REST, GraphQL, gRPC]]
- [[09.2 Integration patterns - API Gateway, брокеры, event-driven и enterprise integrations]]
