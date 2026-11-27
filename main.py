#!/usr/bin/env python3
# api-healthcheck: cek endpoint HTTP, laporkan status + latency + field JSON. Stdlib only.
import argparse
import json
import time
import urllib.error
import urllib.request

UA = "api-healthcheck/1.0"


def probe(url, timeout, expect, body_key):
    t0 = time.monotonic()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            code, raw = r.status, r.read(65536).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        code, raw = e.code, e.read(65536).decode("utf-8", "replace")[:200]
    except Exception as e:
        return {"url": url, "ok": False, "error": "%s: %s" % (type(e).__name__, e),
                "ms": round((time.monotonic() - t0) * 1000, 1)}
    ms = round((time.monotonic() - t0) * 1000, 1)
    res = {"url": url, "code": code, "ms": ms, "ok": code == expect}
    if not res["ok"]:
        res["error"] = "HTTP %d != %d" % (code, expect)
    if body_key:
        try:
            res["body_value"] = json.loads(raw)[body_key]
        except Exception:
            res["body_value"] = None
    return res


def main():
    p = argparse.ArgumentParser(description="Health check sederhana untuk satu atau lebih URL.")
    p.add_argument("urls", nargs="+")
    p.add_argument("--timeout", type=float, default=10.0)
    p.add_argument("--expect", type=int, default=200, help="status HTTP yang diharapkan")
    p.add_argument("--json-key", default=None, help="ambil field JSON ini dari body")
    p.add_argument("--json", action="store_true", help="keluarkan hasil sebagai JSON")
    a = p.parse_args()

    results = [probe(u, a.timeout, a.expect, a.json_key) for u in a.urls]
    if a.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            tag = "OK  " if r["ok"] else "FAIL"
            extra = r.get("error") or (str(r["body_value"]) if "body_value" in r else "")
            print(("%s %s %sms %s %s" % (tag, r.get("code", "-"), r["ms"], r["url"], extra)).rstrip())
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
