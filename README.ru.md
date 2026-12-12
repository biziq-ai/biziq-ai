# BizIQ AI

**Данные о российских компаниях и ИП для разработчиков и ИИ-агентов.** [BizIQ](https://biziq.ru/) помогает найти организацию по ИНН, ОГРН или названию, проверить контрагента и получить доступные финансовые показатели, сведения об исполнительных производствах и записи реестра российского ПО. Через MCP также доступны ЕГРИП, учредители, бренды и товарные знаки.

[English documentation](README.md) · [REST API](https://biziq.ru/api) · [OpenAPI](https://biziq.ru/v1/openapi.json) · [Подключение MCP](https://biziq.ru/api/mcp) · [Skill для агента](skills/biziq-business-data/SKILL.md)

## Быстрый старт

Понадобятся Python 3.11+ и [uv](https://docs.astral.sh/uv/). Публичные запросы работают без регистрации в пределах [текущих лимитов](https://biziq.ru/v1/limits).

```bash
uvx --from git+https://github.com/biziq-ai/biziq-ai.git@v0.1.0 biziq lookup 7707083893
uvx --from git+https://github.com/biziq-ai/biziq-ai.git@v0.1.0 biziq search "Сбербанк" --count 3
uvx --from git+https://github.com/biziq-ai/biziq-ai.git@v0.1.0 biziq risk 1027700132195
```

CLI выводит JSON. Команда `biziq --help` показывает остальные доступные операции, включая финансы, исполнительные производства, историю и поиск ПО правообладателя.

## Python SDK

Установите SDK в активное виртуальное окружение.

```bash
uv pip install 'biziq-sdk @ git+https://github.com/biziq-ai/biziq-ai.git@v0.1.0'
```

```python
from biziq import BizIQClient

with BizIQClient() as client:
    result = client.find_by_id("7707083893")
    for company in result["suggestions"]:
        print(company["value"], company["data"]["ogrn"])

    risk = client.risk("1027700132195")
    print(risk.get("grade"), risk.get("grade_as_of"), risk.get("url"))
```

SDK возвращает ответы API целиком. Передавайте ИНН, ОГРН и ОГРНИП строками. Ошибка `BizIQHTTPError` содержит код HTTP в `status_code` и значение заголовка `retry_after`, если сервер его прислал. [Личный ключ](https://biziq.ru/me#agent-keys) задаётся через `BIZIQ_API_KEY` или аргумент `api_key`.

## MCP и skill

Подключите Codex или Claude Code к действующему MCP-серверу BizIQ по Streamable HTTP.

```bash
codex mcp add biziq --url https://mcp.biziq.ru/
claude mcp add --transport http biziq https://mcp.biziq.ru/
```

Для ChatGPT и Cursor есть [инструкция на сайте](https://biziq.ru/api/mcp). В репозитории лежат [конфигурация подключения](.mcp.json) и [манифест сервера](server.json). Codex может читать личный ключ из окружения через `--bearer-token-env-var BIZIQ_API_KEY`.

Для клиентов с поддержкой stdio доступен локальный адаптер. Он передаёт запросы к инструментам на действующий MCP-сервер BizIQ.

```bash
codex mcp add biziq -- uvx --from 'biziq-sdk[mcp] @ git+https://github.com/biziq-ai/biziq-ai.git@v0.1.0' biziq-mcp
```

Скопируйте [папку `skills/biziq-business-data`](skills/biziq-business-data/) в каталог навыков вашего агента. Пример запроса для агента — найдите Сбербанк по ОГРН 1027700132195, перечислите сигналы риска с датами и дайте ссылку на карточку BizIQ.

## Участие

Сообщайте об ошибках и предлагайте улучшения через [GitHub Issues](https://github.com/biziq-ai/biziq-ai/issues). Укажите команду, версию и ожидаемый результат. Перед отправкой примера удалите ключи доступа.

```bash
uv sync --locked --all-extras
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

[Лицензия MIT](LICENSE) распространяется на код и документацию репозитория. Доступ к API и данным регулируют [условия BizIQ](https://biziq.ru/terms).
