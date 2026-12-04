import pytest
import responses

from scrynum import (
    AuthenticationError,
    ForbiddenError,
    NotFoundError,
    PaymentRequiredError,
    ScrynumClient,
)

BASE = "https://scrynum.com/gw/v1/api"


@pytest.fixture
def client():
    return ScrynumClient(api_key="sk_test_123", base_url="https://scrynum.com")


@responses.activate
def test_domain_lookup_sends_api_key_header(client):
    responses.add(
        responses.GET,
        f"{BASE}/domains/example.com",
        json={"data": {"domain": "example.com"}, "query_time_ms": 1.2},
        status=200,
    )
    result = client.domain_lookup("example.com")
    assert result["data"]["domain"] == "example.com"
    assert responses.calls[0].request.headers["X-API-Key"] == "sk_test_123"


@responses.activate
def test_batch_lookup_posts_domains(client):
    responses.add(
        responses.POST,
        f"{BASE}/domains/batch",
        json={"data": [], "total": 0, "query_time_ms": 0.5},
        status=200,
    )
    client.batch_lookup(["a.com", "b.com"])
    assert responses.calls[0].request.body == b'{"domains": ["a.com", "b.com"]}'


@responses.activate
def test_search_drops_none_params(client):
    responses.add(
        responses.GET,
        f"{BASE}/search",
        json={"data": [], "total": 0, "has_more": False},
        status=200,
    )
    client.search(title="shop", geo_country="US")
    req_url = responses.calls[0].request.url
    assert "title=shop" in req_url
    assert "geo_country=US" in req_url
    assert "zone=" not in req_url


@responses.activate
def test_agg_passes_top_and_filters(client):
    responses.add(
        responses.GET,
        f"{BASE}/agg/cms",
        json={"category": "cms", "data": [], "total": 0, "filtered": True},
        status=200,
    )
    client.agg("cms", top=10, cms_name="WordPress")
    req_url = responses.calls[0].request.url
    assert "top=10" in req_url
    assert "cms_name=WordPress" in req_url


@responses.activate
def test_export_create_then_status(client):
    responses.add(
        responses.POST,
        f"{BASE}/export",
        json={"job_id": "job_1", "status": "pending", "message": "export job created"},
        status=202,
    )
    responses.add(
        responses.GET,
        f"{BASE}/export/job_1",
        json={"id": "job_1", "status": "done"},
        status=200,
    )
    created = client.export_create(filter={"zone": "com"}, format="csv", max_rows=1000)
    assert created["job_id"] == "job_1"
    status = client.export_status(created["job_id"])
    assert status["status"] == "done"


@responses.activate
def test_401_raises_authentication_error(client):
    responses.add(
        responses.GET,
        f"{BASE}/domains/example.com",
        json={"error": "invalid API key"},
        status=401,
    )
    with pytest.raises(AuthenticationError) as exc_info:
        client.domain_lookup("example.com")
    assert exc_info.value.status_code == 401


@responses.activate
def test_402_raises_payment_required_with_balance(client):
    responses.add(
        responses.GET,
        f"{BASE}/domains/example.com",
        json={
            "error": "402 Payment Required",
            "message": "wallet empty — top up at https://scrynum.com/topup",
            "balance_micros": 0,
            "bonus_micros": 0,
        },
        status=402,
    )
    with pytest.raises(PaymentRequiredError) as exc_info:
        client.domain_lookup("example.com")
    assert exc_info.value.balance_micros == 0


@responses.activate
def test_403_raises_forbidden_error(client):
    responses.add(
        responses.GET,
        f"{BASE}/search",
        json={"error": "search mode 'regex' not available on Free plan"},
        status=403,
    )
    with pytest.raises(ForbiddenError):
        client.search(match="regex", title="shop")


@responses.activate
def test_404_raises_not_found_error(client):
    responses.add(
        responses.GET,
        f"{BASE}/export/missing",
        json={"error": "job not found", "code": 404},
        status=404,
    )
    with pytest.raises(NotFoundError):
        client.export_status("missing")


def test_missing_api_key_rejected():
    with pytest.raises(ValueError):
        ScrynumClient(api_key="")
