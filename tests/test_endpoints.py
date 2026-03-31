import os
import tempfile

# Force stubs and use a temporary ledger DB before anything imports the app
os.environ["USE_STUBS"] = "true"
os.environ["CMS_USE_STUBS"] = "true"
os.environ["GSC_USE_STUBS"] = "true"
os.environ["COMPETITOR_USE_STUBS"] = "true"
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
os.environ["DATABASE_PATH"] = _tmp_db.name
_tmp_db.close()

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


# ── Helpers ──────────────────────────────────────────────────────────


def assert_success_shape(resp_json: dict, expected_source: str | None = None):
    """Every endpoint must return {success, data, source}."""
    assert "success" in resp_json
    assert "data" in resp_json
    assert "source" in resp_json
    assert resp_json["success"] is True
    if expected_source:
        assert resp_json["source"] == expected_source


# ── Health ───────────────────────────────────────────────────────────


class TestHealth:
    def test_health_returns_ok(self):
        r = client.get("/health")
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "ok"

    def test_health_reports_stubs_enabled(self):
        r = client.get("/health")
        assert r.json()["use_stubs"] is True


# ── SEO ──────────────────────────────────────────────────────────────


class TestSEO:
    def test_keyword_research_shape(self):
        r = client.post(
            "/tools/seo/keyword-research",
            json={"keyword": "best uk casino", "country": "GB"},
        )
        assert r.status_code == 200
        body = r.json()
        assert_success_shape(body, "stub")

    def test_keyword_research_fields(self):
        r = client.post(
            "/tools/seo/keyword-research",
            json={"keyword": "best uk casino", "country": "GB"},
        )
        data = r.json()["data"]
        for field in ("keyword", "country", "volume", "difficulty", "cpc", "related"):
            assert field in data, f"Missing field: {field}"
        assert isinstance(data["related"], list)
        assert isinstance(data["volume"], int)
        assert isinstance(data["difficulty"], int)
        assert isinstance(data["cpc"], float)

    def test_rank_check_shape(self):
        r = client.post(
            "/tools/seo/rank-check",
            json={"domain": "site.com", "keyword": "best uk casino"},
        )
        assert r.status_code == 200
        assert_success_shape(r.json(), "stub")

    def test_rank_check_fields(self):
        r = client.post(
            "/tools/seo/rank-check",
            json={"domain": "site.com", "keyword": "best uk casino"},
        )
        data = r.json()["data"]
        for field in ("domain", "keyword", "position", "url", "measured_at"):
            assert field in data, f"Missing field: {field}"
        assert isinstance(data["position"], int)


# ── Analytics ────────────────────────────────────────────────────────


class TestAnalytics:
    def test_traffic_shape(self):
        r = client.post(
            "/tools/analytics/traffic",
            json={"site_id": "site_001", "date_range": "last_30_days"},
        )
        assert r.status_code == 200
        assert_success_shape(r.json(), "stub")

    def test_traffic_fields(self):
        r = client.post(
            "/tools/analytics/traffic",
            json={"site_id": "site_001", "date_range": "last_30_days"},
        )
        data = r.json()["data"]
        for field in ("site_id", "date_range", "sessions", "users", "bounce_rate"):
            assert field in data, f"Missing field: {field}"
        assert isinstance(data["sessions"], int)
        assert isinstance(data["users"], int)
        assert isinstance(data["bounce_rate"], float)


# ── CMS ──────────────────────────────────────────────────────────────


class TestCMS:
    def test_publish_shape(self):
        r = client.post(
            "/tools/cms/publish",
            json={
                "site_id": "site_001",
                "title": "Best UK Casinos",
                "content": "Test content",
                "slug": "best-uk-casinos",
                "meta_description": "Test meta",
            },
        )
        assert r.status_code == 200
        assert_success_shape(r.json(), "stub")

    def test_publish_fields_no_prefix(self):
        r = client.post(
            "/tools/cms/publish",
            json={
                "site_id": "site-001",
                "title": "Test",
                "content": "Body",
                "slug": "test",
            },
        )
        data = r.json()["data"]
        for field in ("url", "path", "status"):
            assert field in data, f"Missing field: {field}"
        assert data["status"] == "published"
        assert data["path"] == "/var/www/affiliate/site-001/test/index.html"
        assert data["url"] == "http://68.183.44.120/test/"

    def test_publish_with_url_prefix(self):
        r = client.post(
            "/tools/cms/publish",
            json={
                "site_id": "nigeriawager",
                "title": "Best Betting Sites",
                "content": "<h1>Test</h1>",
                "slug": "best-betting-sites",
                "url_prefix": "/sports-betting/",
            },
        )
        assert r.status_code == 200
        data = r.json()["data"]
        assert data["path"] == "/var/www/affiliate/nigeriawager/sports-betting/best-betting-sites/index.html"
        assert data["url"] == "http://68.183.44.120/sports-betting/best-betting-sites/"
        assert data["status"] == "published"


# ── Ledger ───────────────────────────────────────────────────────────


class TestLedger:
    def test_log_shape(self):
        r = client.post(
            "/tools/ledger/log",
            json={
                "agent": "test_agent",
                "action": "test action",
                "status": "completed",
            },
        )
        assert r.status_code == 200
        assert_success_shape(r.json(), "ledger")

    def test_log_fields(self):
        r = client.post(
            "/tools/ledger/log",
            json={
                "agent": "test_agent",
                "action": "test action",
                "status": "completed",
            },
        )
        data = r.json()["data"]
        assert "id" in data
        assert "timestamp" in data
        assert isinstance(data["id"], int)

    def test_recent_shape(self):
        r = client.get("/tools/ledger/recent?limit=5")
        assert r.status_code == 200
        assert_success_shape(r.json(), "ledger")
        assert isinstance(r.json()["data"], list)

    def test_write_then_read_persists(self):
        # Write a unique entry
        write_r = client.post(
            "/tools/ledger/log",
            json={
                "pipeline_run_id": "persist_test_run",
                "agent": "persist_agent",
                "action": "persistence check",
                "input_summary": "verify write-read",
                "output_summary": "should appear in recent",
                "target_url": "https://test.com/persist",
                "target_kw": "persist keyword",
                "status": "completed",
            },
        )
        assert write_r.json()["success"] is True
        written_id = write_r.json()["data"]["id"]

        # Read back and confirm the entry exists
        read_r = client.get("/tools/ledger/recent?limit=50")
        assert read_r.json()["success"] is True
        entries = read_r.json()["data"]
        ids = [e["id"] for e in entries]
        assert written_id in ids

        # Verify all fields round-tripped
        entry = next(e for e in entries if e["id"] == written_id)
        assert entry["pipeline_run_id"] == "persist_test_run"
        assert entry["agent"] == "persist_agent"
        assert entry["action"] == "persistence check"
        assert entry["input_summary"] == "verify write-read"
        assert entry["output_summary"] == "should appear in recent"
        assert entry["target_url"] == "https://test.com/persist"
        assert entry["target_kw"] == "persist keyword"
        assert entry["status"] == "completed"

    def test_recent_respects_limit(self):
        # Insert 3 entries
        for i in range(3):
            client.post(
                "/tools/ledger/log",
                json={"agent": f"limit_agent_{i}", "action": "limit test", "status": "completed"},
            )
        r = client.get("/tools/ledger/recent?limit=2")
        assert len(r.json()["data"]) == 2


# ── USE_STUBS flag ───────────────────────────────────────────────────


class TestStubFlag:
    def test_all_stub_endpoints_report_stub_source(self):
        """When USE_STUBS=true, SEO/analytics/CMS must report source='stub'."""
        responses = [
            client.post("/tools/seo/keyword-research", json={"keyword": "test"}).json(),
            client.post("/tools/seo/rank-check", json={"domain": "x.com", "keyword": "test"}).json(),
            client.post("/tools/analytics/traffic", json={"site_id": "s1"}).json(),
            client.post("/tools/cms/publish", json={"site_id": "s1", "title": "T", "content": "C", "slug": "s"}).json(),
        ]
        for resp in responses:
            assert resp["source"] == "stub", f"Expected source='stub', got '{resp['source']}'"
