"""Run with python -m unittest discover -s tests. No production credentials used."""
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app
from routers import admin, admin_sessions as sessions


class SessionTests(unittest.TestCase):
    path = "/api/admin/session"
    headers = {"Origin": "https://smxmuse.com", "X-News-Admin": "1"}

    def setUp(self):
        self.client = TestClient(app, base_url="https://api.example.test", headers=self.headers)
        self.addCleanup(self.client.close)
        for module in (admin, sessions):
            self.enterContext(patch.object(module, "ADMIN_REFRESH_TOKEN", "test-only"))
        self.engine = self.enterContext(patch.object(sessions, "engine"))
        self.lookup = self.engine.connect.return_value.__enter__.return_value.execute

    def test_login_and_logout(self):
        self.assertEqual(self.client.post(self.path).status_code, 401)
        self.engine.begin.assert_not_called()
        result = self.client.post(self.path, headers={"X-Admin-Token": "test-only"})
        self.assertEqual(result.status_code, 200)
        cookie = result.headers["set-cookie"]
        for flag in ("Secure", "HttpOnly", "SameSite=None", "Partitioned", "Max-Age=604800"):
            self.assertIn(flag, cookie)
        self.assertNotIn("test-only", cookie)
        self.assertEqual(result.headers["cache-control"], "no-store")
        self.lookup.return_value.scalar.return_value = 1
        self.assertEqual(self.client.get(self.path).status_code, 200)
        self.lookup.return_value.scalar.return_value = None
        self.assertEqual(self.client.get(self.path).status_code, 401)
        self.assertEqual(self.client.post("/admin/refresh-caches").status_code, 401)
        self.assertIn("Max-Age=0", self.client.delete(self.path).headers["set-cookie"])
        self.assertNotIn(sessions.COOKIE, self.client.cookies)

    def test_origin_and_header(self):
        for headers in ({"Origin": "https://example.org"}, {"X-News-Admin": ""}):
            self.assertEqual(self.client.delete(self.path, headers=headers).status_code, 403)
        result = self.client.options(self.path, headers={
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "x-news-admin,x-admin-token",
        })
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.headers["access-control-allow-credentials"], "true")

    def test_news_requires_session_even_with_legacy_header(self):
        for method, path in [
            ("GET", "notes"), ("GET", "notes/test"), ("POST", "notes"),
            ("PUT", "notes/test"), ("DELETE", "notes/test"),
            ("POST", "notes/backfill-entity-links"), ("POST", "article-preview/entities"),
        ]:
            with self.subTest(path=path, method=method):
                result = self.client.request(method, "/api/admin/" + path,
                                             headers={"X-Admin-Token": "test-only"})
                self.assertEqual(result.status_code, 401)
        self.assertEqual(self.client.get("/").status_code, 200)
