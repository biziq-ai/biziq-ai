from __future__ import annotations

import os
from importlib.metadata import version
from typing import Any, Literal, Self

import httpx

JsonObject = dict[str, Any]
EnforcementState = Literal["all", "active", "completed"]


class BizIQError(RuntimeError):
    """The BizIQ request failed or returned an unexpected response."""


class BizIQHTTPError(BizIQError):
    """A non-success HTTP response from BizIQ."""

    def __init__(self, status_code: int, retry_after: str | None = None) -> None:
        self.status_code = status_code
        self.retry_after = retry_after
        if status_code == 429:
            message = "BizIQ rate limit reached (HTTP 429)"
        elif status_code in (401, 403):
            message = f"BizIQ access denied (HTTP {status_code})"
        else:
            message = f"BizIQ returned HTTP {status_code}"
        if retry_after:
            message += f". Retry-After: {retry_after}"
        super().__init__(message)


class BizIQClient:
    """Read registry data using the live API at https://biziq.ru."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        timeout: float = 20.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        """Read BIZIQ_API_KEY if api_key is None. Pass an empty key for anonymous access."""
        key = api_key if api_key is not None else os.environ.get("BIZIQ_API_KEY", "")
        headers = {
            "Accept": "application/json",
            "User-Agent": f"biziq-sdk/{version('biziq-sdk')}",
        }
        if key:
            headers["Authorization"] = f"Bearer {key}"
        self._http = httpx.Client(
            base_url="https://biziq.ru",
            headers=headers,
            timeout=timeout,
            transport=transport,
        )

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def close(self) -> None:
        self._http.close()

    def find_by_id(self, query: str, *, count: int = 1) -> JsonObject:
        """Find a company by its INN or OGRN."""
        return self._request("POST", "/findById/party", {"query": query, "count": count})

    def suggest(self, query: str, *, count: int = 5) -> JsonObject:
        """Search for companies by name or partial identifier."""
        return self._request("POST", "/suggest/party", {"query": query, "count": count})

    def risk(self, query: str) -> JsonObject:
        """Get counterparty risk signals and the published reliability grade."""
        return self._request("GET", "/v1/risk/party", {"query": query})

    def finances(self, query: str) -> JsonObject:
        """Get available annual financial indicators by company INN or OGRN."""
        return self._request("GET", "/v1/finances/party", {"query": query})

    def enforcements(
        self, query: str, *, state: EnforcementState = "all", limit: int = 50
    ) -> JsonObject:
        """Get enforcement proceedings by INN or company OGRN."""
        return self._request(
            "GET", "/v1/enforcements/party", {"query": query, "state": state, "limit": limit}
        )

    def history(
        self,
        query: str,
        *,
        count: int = 100,
        from_date: str | None = None,
        to_date: str | None = None,
    ) -> JsonObject:
        """Get registry events. Optional date bounds use YYYY-MM-DD."""
        params: JsonObject = {"query": query, "count": count}
        if from_date is not None:
            params["from"] = from_date
        if to_date is not None:
            params["to"] = to_date
        return self._request("POST", "/history/party", params)

    def software(self, query: str) -> JsonObject:
        """Find software registry entries linked to a company or sole proprietor."""
        return self._request("GET", "/v1/software/party", {"query": query})

    def limits(self) -> JsonObject:
        """Read current API quotas and rules for access keys."""
        return self._request("GET", "/v1/limits")

    def _request(self, method: str, path: str, payload: JsonObject | None = None) -> JsonObject:
        try:
            if method == "POST":
                response = self._http.post(path, json=payload)
            else:
                response = self._http.get(path, params=payload)
        except httpx.TimeoutException as exc:
            raise BizIQError("BizIQ request timed out") from exc
        except httpx.RequestError as exc:
            raise BizIQError("Could not reach the BizIQ API") from exc

        if not response.is_success:
            raise BizIQHTTPError(response.status_code, response.headers.get("Retry-After"))

        try:
            result = response.json()
        except ValueError as exc:
            raise BizIQError("BizIQ returned invalid JSON") from exc
        if not isinstance(result, dict):
            raise BizIQError("BizIQ returned an unexpected JSON response")
        return result
