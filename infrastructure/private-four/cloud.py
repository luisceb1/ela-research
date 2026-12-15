"""Adapted from ela-research infrastructure/hetzner/smoke.py for the private pilot."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.hetzner.cloud/v1"
OWNER = "ela-private-four-v1"
LOCATION = "nbg1"
SERVER_TYPE = "ccx43"
LEASE_SECONDS = 5 * 3600
NAME = re.compile(r"ela-four-[0-9]+-[0-9]+\Z")
# Run 49544649742 left its server up for 47 minutes because one HTTP 504 stopped both
# the controller's cleanup and the verification job. Cleanup now retries.
TRANSIENT_HTTP = (429, 500, 502, 503, 504)
REQUEST_RETRIES = 5
CLEANUP_BUDGET_S = 900


class Cloud:
    def __init__(self, token):
        if not token:
            raise ValueError("HCLOUD_TOKEN is missing")
        self.token = token

    def request(self, method, path, payload=None, missing_ok=False, retries=None):
        """Call the API. GET and DELETE are retried on transient errors (429, 5xx,
        network); POST is not, so a retry can never create a second resource."""
        if retries is None:
            retries = REQUEST_RETRIES if method in ("GET", "DELETE") else 0
        for attempt in range(retries + 1):
            request = urllib.request.Request(
                API + path,
                data=None if payload is None else json.dumps(payload).encode(),
                headers={"Authorization": f"Bearer {self.token}",
                         "Content-Type": "application/json"},
                method=method,
            )
            try:
                with urllib.request.urlopen(request, timeout=20) as response:
                    body = response.read()
                    return json.loads(body) if body else {}
            except urllib.error.HTTPError as error:
                if missing_ok and error.code == 404:
                    return None
                # API responses may contain secrets; log status only.
                failure = RuntimeError(f"Hetzner {method} {path.split('?')[0]}: HTTP {error.code}")
                if error.code not in TRANSIENT_HTTP:
                    raise failure from None
            except (urllib.error.URLError, OSError) as error:
                failure = RuntimeError(f"Hetzner {method} {path.split('?')[0]}: {type(error).__name__}")
            if attempt == retries:
                raise failure from None
            print("Hetzner retry", method, path.split("?")[0], attempt + 1, flush=True)
            time.sleep(min(5 * 2**attempt, 60))

    def managed(self, kind):
        page = 1
        while page is not None:
            query = urllib.parse.urlencode(
                {"label_selector": f"managed-by={OWNER}", "page": page})
            result = self.request("GET", f"/{kind}?{query}")
            yield from result[kind]
            page = result["meta"]["pagination"]["next_page"]


def owned(resource, name=None, now=None):
    labels = resource.get("labels", {})
    candidate = resource.get("name", "")
    if not NAME.fullmatch(candidate) or labels.get("managed-by") != OWNER:
        return False
    if labels.get("run-name") != candidate:
        return False
    if name is not None:
        return candidate == name
    expiry = labels.get("expires-at", "")
    return expiry.isdigit() and int(expiry) <= now


def wait_until(predicate, seconds):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(5)
    raise TimeoutError("Resource did not reach expected state")


def cleanup(cloud, name=None, now=None, budget=None):
    """Remove only resources with the exact pilot name and ownership labels.

    The whole pass is repeated on API or timeout errors for up to CLEANUP_BUDGET_S
    seconds; after that the last error is raised, so a failure is never silent.
    """
    budget = CLEANUP_BUDGET_S if budget is None else budget
    deadline = time.monotonic() + budget
    attempt = 0
    while True:
        attempt += 1
        try:
            return _cleanup_once(cloud, name, now)
        except (RuntimeError, TimeoutError, OSError) as error:
            if time.monotonic() >= deadline:
                print("Cleanup failed after", attempt, "passes:", type(error).__name__, flush=True)
                raise
            print("Cleanup pass", attempt, "failed:", type(error).__name__, "- retrying", flush=True)
            time.sleep(30)


def _cleanup_once(cloud, name=None, now=None):
    if name is None and now is None:
        now = int(time.time())
    for kind in ("servers", "primary_ips", "ssh_keys"):
        for resource in list(cloud.managed(kind)):
            if not owned(resource, name, now):
                continue
            resource_id = resource["id"]
            path = f"/{kind}/{resource_id}"
            if kind == "primary_ips":
                # Server deletion and automatic IP deletion can settle separately.
                def detached_or_gone():
                    current = cloud.request("GET", path, missing_ok=True)
                    return current is None or current.get("primary_ip", current).get("assignee_id") is None

                wait_until(detached_or_gone, 90)
            cloud.request("DELETE", path, missing_ok=True)
            wait_until(lambda: cloud.request("GET", path, missing_ok=True) is None, 60)

    def no_remaining():
        return not any(
            owned(item, name, now)
            for kind in ("servers", "primary_ips", "ssh_keys")
            for item in cloud.managed(kind)
        )

    wait_until(no_remaining, 60)
    print("Cleanup verified: no matching pilot resources remain.", flush=True)


def labels_for(name, now, lease_seconds=LEASE_SECONDS):
    if not NAME.fullmatch(name):
        raise ValueError("Invalid pilot run name")
    return {"managed-by": OWNER, "run-name": name,
            "expires-at": str(now + lease_seconds)}


def check_price(cloud):
    from decimal import Decimal
    result = cloud.request("GET", f"/server_types?name={SERVER_TYPE}")
    types = result["server_types"]
    if len(types) != 1:
        raise RuntimeError("Could not confirm server type")
    matches = [p for p in types[0]["prices"] if p["location"] == LOCATION]
    if len(matches) != 1:
        raise RuntimeError("Could not confirm location price")
    hourly = Decimal(matches[0]["price_hourly"]["gross"])
    if not Decimal("0") < hourly <= Decimal("0.56"):
        raise RuntimeError("Hourly server rate exceeds the approved estimate")
    print(f"Confirmed server rate: EUR {hourly}/hour gross, plus IPv4.", flush=True)


def run(cloud, name, output, workload=None, lease_seconds=LEASE_SECONDS):
    if any(resource for kind in ("servers", "primary_ips", "ssh_keys")
           for resource in cloud.managed(kind)):
        raise RuntimeError("A managed pilot resource exists. Clean it up first.")
    check_price(cloud)
    labels = labels_for(name, int(time.time()), lease_seconds)
    start = time.monotonic()
    try:
        with tempfile.TemporaryDirectory() as directory:
            key = Path(directory) / "ssh"
            subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "",
                            "-f", str(key)], check=True, timeout=20)
            ssh_key = cloud.request("POST", "/ssh_keys", {
                "name": name, "public_key": key.with_suffix(".pub").read_text().strip(),
                "labels": labels,
            })["ssh_key"]
            address = cloud.request("POST", "/primary_ips", {
                "name": name, "type": "ipv4", "location": LOCATION,
                "auto_delete": True, "labels": labels,
            })["primary_ip"]
            server = cloud.request("POST", "/servers", {
                "name": name, "server_type": SERVER_TYPE, "location": LOCATION,
                "image": "ubuntu-24.04", "ssh_keys": [ssh_key["id"]],
                "labels": labels, "start_after_create": True,
                "public_net": {"enable_ipv4": True, "ipv4": address["id"],
                               "enable_ipv6": False},
            })["server"]
            server_id = server["id"]
            wait_until(lambda: cloud.request("GET", f"/servers/{server_id}")["server"]["status"] == "running", 180)
            host = address["ip"]
            ssh = ["ssh", "-i", str(key), "-o", "BatchMode=yes",
                   "-o", "StrictHostKeyChecking=accept-new",
                   "-o", f"UserKnownHostsFile={directory}/known_hosts",
                   "-o", "ConnectTimeout=5", f"root@{host}"]
            def ready():
                result = subprocess.run(ssh + ["true"], capture_output=True, timeout=15)
                return result.returncode == 0
            wait_until(ready, 180)
            if workload is not None:
                workload(ssh, output)
                return
    finally:
        cleanup(cloud, name=name)

