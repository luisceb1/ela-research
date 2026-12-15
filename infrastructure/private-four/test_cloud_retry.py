"""Offline checks that Hetzner API calls and cleanup survive transient errors. No network."""
import io
import unittest
import urllib.error
from unittest.mock import patch

import cloud

NAME = "ela-four-123-1"
LABELS = {"managed-by": cloud.OWNER, "run-name": NAME, "expires-at": "1"}


def http_error(code):
    return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(b""))


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class RequestRetryTests(unittest.TestCase):
    def setUp(self):
        p = patch.object(cloud.time, "sleep")
        self.sleep = p.start()
        self.addCleanup(p.stop)
        self.api = cloud.Cloud("t")

    def call(self, effects, method="GET", **kw):
        with patch.object(cloud.urllib.request, "urlopen", side_effect=effects) as op:
            try:
                return self.api.request(method, "/servers", **kw), op.call_count
            except RuntimeError as e:
                return e, op.call_count

    def test_504_then_success_is_retried(self):
        result, calls = self.call([http_error(504), http_error(502), Response(b'{"ok": 1}')])
        self.assertEqual((result, calls), ({"ok": 1}, 3))

    def test_network_error_is_retried(self):
        result, calls = self.call([urllib.error.URLError("reset"), Response(b"{}")])
        self.assertEqual((result, calls), ({}, 2))

    def test_delete_is_retried(self):
        result, calls = self.call([http_error(503), Response(b"")], method="DELETE")
        self.assertEqual((result, calls), ({}, 2))

    def test_post_is_never_retried(self):
        result, calls = self.call([http_error(504), Response(b"{}")], method="POST")
        self.assertIsInstance(result, RuntimeError)
        self.assertEqual(calls, 1)

    def test_auth_error_is_not_retried(self):
        result, calls = self.call([http_error(401), Response(b"{}")])
        self.assertIn("HTTP 401", str(result))
        self.assertEqual(calls, 1)

    def test_missing_is_none_without_retry(self):
        result, calls = self.call([http_error(404)], missing_ok=True)
        self.assertEqual((result, calls), (None, 1))

    def test_persistent_504_raises_after_retries(self):
        result, calls = self.call([http_error(504)] * (cloud.REQUEST_RETRIES + 1))
        self.assertIn("HTTP 504", str(result))
        self.assertEqual(calls, cloud.REQUEST_RETRIES + 1)


class FlakyCloud:
    """Holds one labelled server, IP and key; the first `failures` listings raise."""

    def __init__(self, failures):
        self.failures = failures
        self.rows = {k: [{"id": i, "name": NAME, "labels": LABELS, "assignee_id": None}]
                     for i, k in enumerate(("servers", "primary_ips", "ssh_keys"), 1)}

    def managed(self, kind):
        if self.failures:
            self.failures -= 1
            raise RuntimeError("Hetzner GET /servers: HTTP 504")
        return iter(list(self.rows[kind]))

    def request(self, method, path, missing_ok=False):
        kind, rid = path.strip("/").split("/")
        item = next((r for r in self.rows[kind] if r["id"] == int(rid)), None)
        if method == "DELETE":
            self.rows[kind] = [r for r in self.rows[kind] if r["id"] != int(rid)]
            return {}
        return item


class CleanupRetryTests(unittest.TestCase):
    def setUp(self):
        p = patch.object(cloud.time, "sleep")
        p.start()
        self.addCleanup(p.stop)

    def test_cleanup_retries_until_resources_are_gone(self):
        api = FlakyCloud(failures=3)
        cloud.cleanup(api, name=NAME)
        self.assertEqual({k: len(v) for k, v in api.rows.items()},
                         {"servers": 0, "primary_ips": 0, "ssh_keys": 0})

    def test_cleanup_raises_when_budget_is_spent(self):
        api = FlakyCloud(failures=10**6)
        with self.assertRaises(RuntimeError):
            cloud.cleanup(api, name=NAME, budget=0)
        self.assertEqual(len(api.rows["servers"]), 1)

    def test_expire_mode_removes_only_expired_labelled_resources(self):
        api = FlakyCloud(failures=0)
        api.rows["servers"].append({"id": 9, "name": "ela-four-999-1",
                                    "labels": {"managed-by": cloud.OWNER, "run-name": "ela-four-999-1",
                                               "expires-at": "99999999999"}})
        cloud.cleanup(api, name=None)
        self.assertEqual([r["id"] for r in api.rows["servers"]], [9])


if __name__ == "__main__":
    unittest.main()
