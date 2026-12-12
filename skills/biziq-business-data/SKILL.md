---
name: biziq-business-data
description: Look up Russian companies and sole proprietors in BizIQ by INN, OGRN, OGRNIP or name. Use for ЕГРЮЛ, ЕГРИП, проверка контрагента, реквизиты, надёжность, финансы, учредители, товарные знаки and the Russian software registry.
---

# BizIQ business data

Use the BizIQ MCP server at `https://mcp.biziq.ru/`. Discover the tools exposed by the connected host. The upstream publishes names such as `biz_find_company`. Hosts may prepend their own namespace.

| Task | Tool and arguments |
| --- | --- |
| Find a company by INN or OGRN | `biz_find_company` with `query` |
| Find a sole proprietor by INN or OGRNIP | `biz_find_ie` with `query` |
| Find candidates by name | `biz_search` with `query` and a small `limit` |
| Check counterparty risk | `biz_counterparty_risk` with `query` |
| Read company finances or founder records | `biz_finances` or `biz_company_founders` with `ogrn` |
| Find patents or registered software linked to an owner | `biz_patents_for` or `biz_software_registry_for` with the owner's identifier supported by the tool schema |

- Keep identifiers as strings. For ambiguous names, show matching candidates with their identifiers and region before attributing data to a specific entity.
- Keep a brand distinct from its legal entity. When examining a brand, use `biz_brand_get` and `biz_brand_holders` if its slug is known. Verify the holder and dates before linking the brand to a company or sole proprietor.
- Cite the BizIQ URLs returned by the tools. Preserve registry or reporting dates, and describe missing financial figures or data as missing. Report risk signals with their dates and the available methodology link.
- Pass `lang=en` for English labels and explanations when available. Preserve registered names and addresses as returned.
- When MCP is unavailable, use the [BizIQ REST API](https://biziq.ru/api) for the endpoints it exposes. The [live OpenAPI document](https://biziq.ru/v1/openapi.json) describes request and response shapes.
