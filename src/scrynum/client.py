import requests

from .exceptions import (
    AuthenticationError,
    ForbiddenError,
    NotFoundError,
    PaymentRequiredError,
    ScrynumError,
    ValidationError,
)

DEFAULT_BASE_URL = "https://scrynum.com"
API_PREFIX = "/gw/v1/api"

_ERROR_CLASSES = {
    400: ValidationError,
    401: AuthenticationError,
    402: PaymentRequiredError,
    403: ForbiddenError,
    404: NotFoundError,
}

# Friendly category names accepted by /agg/{category} — the gateway maps
# these to the underlying ClickHouse field name server-side (see
# mapAggCategory in StorageDGW), so the SDK passes them through as-is.
AGG_CATEGORIES = (
    "cms", "server", "zone", "tld", "country", "geo_country", "issuer",
    "issuer_o", "asn", "geo_asn", "status", "zone_type", "hosting_platform",
    "issuer_cn", "issuer_c", "cert_c", "cert_o", "geo_region", "geo_city",
    "geo_org", "registered_domain",
)


class ScrynumClient:
    """Client for the Scrynum domain intelligence API.

    >>> client = ScrynumClient(api_key="sk_live_...")
    >>> client.domain_lookup("example.com")
    """

    def __init__(self, api_key, base_url=DEFAULT_BASE_URL, timeout=30, session=None):
        if not api_key:
            raise ValueError("api_key is required")
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()

    def _request(self, method, path, params=None, json_body=None, stream=False):
        url = f"{self.base_url}{API_PREFIX}{path}"
        resp = self.session.request(
            method,
            url,
            params=params,
            json=json_body,
            headers={"X-API-Key": self.api_key},
            timeout=self.timeout,
            stream=stream,
        )
        if resp.status_code >= 400:
            self._raise_for_error(resp)
        return resp

    @staticmethod
    def _raise_for_error(resp):
        body = None
        try:
            body = resp.json()
        except ValueError:
            pass
        message = None
        if isinstance(body, dict):
            message = body.get("message") or body.get("error")
        message = message or resp.text or f"HTTP {resp.status_code}"
        error_cls = _ERROR_CLASSES.get(resp.status_code, ScrynumError)
        raise error_cls(message, status_code=resp.status_code, body=body)

    # -- Lookups -----------------------------------------------------

    def domain_lookup(self, domain):
        """GET /domains/{domain} — full record for one domain."""
        return self._request("GET", f"/domains/{domain}").json()

    def batch_lookup(self, domains):
        """POST /domains/batch — up to the plan's batch size limit."""
        return self._request(
            "POST", "/domains/batch", json_body={"domains": list(domains)}
        ).json()

    def search(
        self,
        *,
        match=None,
        limit=None,
        cursor=None,
        domain=None,
        zone=None,
        tld=None,
        zone_type=None,
        hosting_platform=None,
        is_subdomain=None,
        is_platform_subdomain=None,
        is_infrastructure=None,
        status=None,
        ip=None,
        server=None,
        title=None,
        cert_cn=None,
        cert_o=None,
        cert_ou=None,
        cert_c=None,
        issuer_cn=None,
        issuer_o=None,
        issuer_ou=None,
        issuer_c=None,
        san_dns=None,
        san_ip=None,
        geo_country=None,
        geo_region=None,
        geo_city=None,
        geo_asn=None,
        geo_org=None,
        cms=None,
        cms_version=None,
        cms_is_cms=None,
        registered_domain=None,
    ):
        """GET /search — filters mirror the query parameters documented at
        /docs/api-reference. `cursor` is the opaque value returned in a
        previous response's `cursor` field, for pagination."""
        params = {k: v for k, v in locals().items() if k != "self" and v is not None}
        return self._request("GET", "/search", params=params).json()

    def stats(self):
        """GET /stats — dataset-wide totals and category breakdowns."""
        return self._request("GET", "/stats").json()

    def agg(self, category, top=None, **filters):
        """GET /agg/{category} — `category` is one of AGG_CATEGORIES.

        Extra filter kwargs are forwarded as query parameters as-is
        (e.g. geo_country="US", cms_name="WordPress"). Note the backend's
        own field names for this endpoint (cms_name, web_server_name,
        cert_issuer_o, http_status) differ from the names /search uses
        (cms, server, issuer_o, status) — pass whichever your plan's
        /agg response actually reflects, not the /search names.
        """
        params = dict(filters)
        if top is not None:
            params["top"] = top
        return self._request("GET", f"/agg/{category}", params=params).json()

    # -- Exports -------------------------------------------------------

    def export_create(
        self, filter=None, format="csv", fields=None, label=None, max_rows=None, preset_id=None
    ):
        """POST /export — returns {job_id, status, message}; poll
        export_status(job_id) until status is terminal, then
        export_download(job_id)."""
        body = {"filter": filter or {}, "format": format}
        if fields is not None:
            body["fields"] = fields
        if label is not None:
            body["label"] = label
        if max_rows is not None:
            body["max_rows"] = max_rows
        if preset_id is not None:
            body["preset_id"] = preset_id
        return self._request("POST", "/export", json_body=body).json()

    def export_list(self):
        """GET /export — all export jobs owned by this API key's user."""
        return self._request("GET", "/export").json()

    def export_status(self, job_id):
        """GET /export/{id}. If polling this in a loop, wait at least 5
        seconds between calls — the API debounces identical requests made
        faster than that and raises ScrynumError instead of returning
        status."""
        return self._request("GET", f"/export/{job_id}").json()

    def export_cancel(self, job_id):
        """DELETE /export/{id}."""
        self._request("DELETE", f"/export/{job_id}")

    def export_download(self, job_id, dest_path=None):
        """GET /export/{id}/download. Without `dest_path`, returns the raw
        response bytes; with it, streams to that file path and returns the
        path."""
        resp = self._request("GET", f"/export/{job_id}/download", stream=bool(dest_path))
        if not dest_path:
            return resp.content
        with open(dest_path, "wb") as f:
            f.writelines(resp.iter_content(chunk_size=1 << 16))
        return dest_path
