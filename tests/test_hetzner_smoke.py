import importlib.util
import io
from pathlib import Path
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "hetzner_smoke", Path(__file__).resolve().parents[1] / "infrastructure/hetzner/smoke.py"
)
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)


class DelayedCloud:
    """A deleted server's primary IP can remain assigned in API responses."""
    def __init__(self, name):
        labels = smoke.labels_for(name, 1000)
        self.rows = {
            "servers": [{"id": 1, "name": name, "labels": labels}],
            "primary_ips": [
                {"id": 2, "name": name, "labels": labels, "assignee_id": 1},
                {"id": 4, "name": "unrelated", "labels": {}, "assignee_id": 99},
            ],
            "ssh_keys": [{"id": 3, "name": name, "labels": labels}],
        }
        self.ip_reads = 0
        self.deleted = []

    def managed(self, kind):
        return iter(self.rows[kind])

    def request(self, method, path, missing_ok=False):
        kind, resource_id = path.strip("/").split("/")
        resource_id = int(resource_id)
        entries = self.rows[kind]
        item = next((row for row in entries if row["id"] == resource_id), None)
        if method == "DELETE":
            if kind == "primary_ips" and item and item["assignee_id"] is not None:
                raise AssertionError("IP deleted while still assigned")
            self.deleted.append((kind, resource_id))
            self.rows[kind] = [row for row in entries if row["id"] != resource_id]
            return {}
        if kind == "primary_ips" and item and resource_id == 2:
            self.ip_reads += 1
            if self.ip_reads == 3:
                item["assignee_id"] = None
            return {"primary_ip": item}
        return None if item is None else {kind[:-1]: item}


class HetznerCleanupTest(unittest.TestCase):
    def test_ip_detaches_after_server_deletion(self):
        name = "ela-smoke-123-1"
        cloud = DelayedCloud(name)
        with patch.object(smoke.time, "sleep", lambda _: None):
            smoke.cleanup(cloud, name=name)
            smoke.cleanup(cloud, name=name)
        self.assertEqual(cloud.ip_reads, 3)
        self.assertEqual(
            cloud.deleted, [("servers", 1), ("primary_ips", 2), ("ssh_keys", 3)]
        )
        self.assertEqual([row["id"] for row in cloud.rows["primary_ips"]], [4])


class RequestRetryTest(unittest.TestCase):
    """Run 49801404886 failed on one `GET /servers: HTTP 503`; GETs now retry."""

    def _cloud(self):
        return smoke.Cloud("token")

    def _raise(self, code):
        return urllib.error.HTTPError("https://api", code, "err", {}, None)

    def test_get_retries_transient_status_then_succeeds(self):
        calls = []

        def fake_urlopen(request, timeout=None):
            calls.append(request.get_method())
            if len(calls) < 3:
                raise self._raise(503)
            return io.BytesIO(b'{"servers": []}')

        with patch.object(smoke.urllib.request, "urlopen", fake_urlopen), \
                patch.object(smoke.time, "sleep", lambda _: None):
            self.assertEqual(self._cloud().request("GET", "/servers"), {"servers": []})
        self.assertEqual(len(calls), 3)

    def test_get_gives_up_after_the_retry_budget(self):
        calls = []

        def fake_urlopen(request, timeout=None):
            calls.append(1)
            raise self._raise(503)

        with patch.object(smoke.urllib.request, "urlopen", fake_urlopen), \
                patch.object(smoke.time, "sleep", lambda _: None):
            with self.assertRaises(RuntimeError) as caught:
                self._cloud().request("GET", "/servers")
        self.assertIn("HTTP 503", str(caught.exception))
        self.assertEqual(len(calls), smoke.REQUEST_RETRIES + 1)

    def test_post_is_never_retried(self):
        calls = []

        def fake_urlopen(request, timeout=None):
            calls.append(1)
            raise self._raise(503)

        with patch.object(smoke.urllib.request, "urlopen", fake_urlopen), \
                patch.object(smoke.time, "sleep", lambda _: None):
            with self.assertRaises(RuntimeError):
                self._cloud().request("POST", "/servers", payload={"name": "x"})
        self.assertEqual(len(calls), 1, "a retried POST could create a second server")

    def test_permanent_status_is_not_retried(self):
        calls = []

        def fake_urlopen(request, timeout=None):
            calls.append(1)
            raise self._raise(401)

        with patch.object(smoke.urllib.request, "urlopen", fake_urlopen), \
                patch.object(smoke.time, "sleep", lambda _: None):
            with self.assertRaises(RuntimeError):
                self._cloud().request("GET", "/servers")
        self.assertEqual(len(calls), 1)

    def test_missing_ok_still_returns_none_on_404(self):
        with patch.object(smoke.urllib.request, "urlopen",
                          lambda request, timeout=None: (_ for _ in ()).throw(
                              urllib.error.HTTPError("https://api", 404, "x", {}, None))), \
                patch.object(smoke.time, "sleep", lambda _: None):
            self.assertIsNone(self._cloud().request("GET", "/servers/1", missing_ok=True))
