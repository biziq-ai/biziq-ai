# BizIQ AI

**Russian company registry data for developers and AI agents.** Look up companies by INN or OGRN, search the Russian EGRUL registry, check counterparty risk, and retrieve financial indicators and enforcement proceedings from [BizIQ](https://biziq.ru/). The MCP service also covers sole proprietors (EGRIP), founders, brands, trademarks and the Russian software registry.

[Документация на русском](README.ru.md) · [REST API](https://biziq.ru/en/api) · [Live OpenAPI](https://biziq.ru/v1/openapi.json) · [MCP setup](https://biziq.ru/en/api/mcp) · [Agent skill](skills/biziq-business-data/SKILL.md)

## Quick start

Use Python 3.11+ and [uv](https://docs.astral.sh/uv/). The public endpoints work anonymously within the [current usage limits](https://biziq.ru/v1/limits).

```bash
uvx --from git+https://github.com/biziq-ai/biziq-ai.git@v0.1.0 biziq lookup 7707083893
uvx --from git+https://github.com/biziq-ai/biziq-ai.git@v0.1.0 biziq search "Сбербанк" --count 3
uvx --from git+https://github.com/biziq-ai/biziq-ai.git@v0.1.0 biziq risk 1027700132195
```

The CLI writes JSON to standard output. Run `biziq --help` for `finances`, `enforcements`, `history`, `software` and `limits`. Install a persistent command with `uv tool install --from git+https://github.com/biziq-ai/biziq-ai.git@v0.1.0 biziq-sdk`.

## Python SDK

Install into an active virtual environment.

```bash
uv pip install 'biziq-sdk @ git+https://github.com/biziq-ai/biziq-ai.git@v0.1.0'
```

```python
from biziq import BizIQClient

with BizIQClient() as client:
    company = client.find_by_id("7707083893")
    for match in company["suggestions"]:
        print(match["value"], match["data"]["ogrn"])

    risk = client.risk("1027700132195")
    print(risk.get("grade"), risk.get("grade_as_of"), risk.get("url"))
```

The SDK returns the original JSON objects. Keep identifiers as strings and preserve any provenance and reporting dates in the response. HTTP errors expose `status_code` and `retry_after` on `BizIQHTTPError`. Set `BIZIQ_API_KEY` or pass `BizIQClient(api_key=...)` to use a [personal key](https://biziq.ru/me#agent-keys).

## MCP and agent skill

The hosted MCP endpoint is `https://mcp.biziq.ru/` over Streamable HTTP. Add it to Codex or Claude Code.

```bash
codex mcp add biziq --url https://mcp.biziq.ru/
claude mcp add --transport http biziq https://mcp.biziq.ru/
```

Use [the MCP setup guide](https://biziq.ru/en/api/mcp) for ChatGPT and Cursor. This repository includes [a remote client config](.mcp.json) and [the BizIQ MCP manifest](server.json). To use a personal key with Codex, add `--bearer-token-env-var BIZIQ_API_KEY` to the command.

For hosts that launch MCP over stdio, use the optional bridge. It forwards tool discovery and calls to the same BizIQ service.

```bash
codex mcp add biziq -- uvx --from 'biziq-sdk[mcp] @ git+https://github.com/biziq-ai/biziq-ai.git@v0.1.0' biziq-mcp
```

Copy [`skills/biziq-business-data`](skills/biziq-business-data/) to your agent's skill directory. Ask the agent to find Sberbank by OGRN 1027700132195, summarize the risk signals with their dates, and cite the BizIQ company card.

## Contributing

Report bugs and propose changes through [GitHub Issues](https://github.com/biziq-ai/biziq-ai/issues). Include the command, SDK version, expected result, and a reproduction stripped of credentials. Pull requests can run the same checks as CI.

```bash
uv sync --locked --all-extras
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

The [MIT license](LICENSE) applies to the toolkit code and documentation. Access to the hosted API and its data follows the [BizIQ terms](https://biziq.ru/terms).
