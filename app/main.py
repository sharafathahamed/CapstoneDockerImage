"""NimbusDocs API (Capstone 06). Learners do not modify this file.

Set CLOUD and REGION at deploy time; /version reports them so you can tell which stack answered.
/bench does a fixed amount of CPU and disk work so every region is measured on identical work.
"""
import hashlib
import os
import tempfile
import time
from collections import deque

from fastapi.responses import JSONResponse

from platform_lib import create_app

PROFILES = {"light": (2_000, 64), "standard": (20_000, 256), "heavy": (80_000, 1024)}  # hash rounds, KiB written
RECENT = deque(maxlen=500)
app = create_app("nimbusdocs-api")


@app.get("/bench")
def bench(work: str = "standard"):
    if work not in PROFILES:
        return JSONResponse({"code": "UNKNOWN_PROFILE", "allowed": sorted(PROFILES)}, status_code=400)
    rounds, kib = PROFILES[work]
    t0 = time.perf_counter()
    h = b"nimbus"
    for _ in range(rounds):
        h = hashlib.sha256(h).digest()
    with tempfile.NamedTemporaryFile() as f:
        f.write(os.urandom(1024) * kib)
        f.flush()
        f.seek(0)
        f.read()
    ms = round((time.perf_counter() - t0) * 1000, 2)
    RECENT.append(ms)
    return {"profile": work, "serverMs": ms, "digest": h.hex()[:16], "cloud": os.getenv("CLOUD", "local"),
            "region": os.getenv("REGION", "local")}


@app.get("/metrics-summary")
def summary():
    xs = sorted(RECENT)
    if not xs:
        return {"count": 0}
    pick = lambda q: xs[min(len(xs) - 1, int(q * len(xs)))]
    return {"count": len(xs), "p50": pick(0.5), "p95": pick(0.95), "p99": pick(0.99)}
