# BizIQ developer integration landscape

Reviewed 2026-12-12.

- [AeroTab AI](https://github.com/iNiKe/aerotab-ai) combines installable Python tooling, a versioned quick start, bilingual docs and an installable agent skill. BizIQ can follow the same distribution model.
- [DaData's organization lookup](https://dadata.ru/api/find-party/) and [organization suggestions](https://dadata.ru/api/suggest/party/) show the established `findById` and `suggest` conventions. The BizIQ SDK keeps the BizIQ response envelope so callers retain metadata alongside the suggestions.
- The [BizIQ OpenAPI document](https://biziq.ru/v1/openapi.json) describes the production REST API. Anonymous requests to lookup, search and risk succeeded. The [live limits endpoint](https://biziq.ru/v1/limits) documents optional authentication and current quotas.
- The [BizIQ MCP endpoint](https://mcp.biziq.ru/) answered JSON-RPC initialization, discovery and a company lookup on 2026-12-12. It advertises underscore names such as `biz_find_company`. Use the existing remote service and the [Streamable HTTP transport](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports).
- Ship a portable [Agent Skill](https://agentskills.io/specification) with examples grounded in the live tool schemas. Use [GitHub topics](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics) and bilingual search terms to help developers find the repository.
