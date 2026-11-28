from __future__ import annotations

import os
import sqlite3
import time
from datetime import UTC, datetime
from typing import Literal

import httpx
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="QuickComm WBR Auto — 3P Automated WBR/MBR Telemetry", version="0.1.0")


class WBRReq(BaseModel):
    city: str = Field(..., min_length=1, max_length=64)
    gmv_inr: float = Field(..., ge=0)
    cancel_rate_pct: float = Field(..., ge=0.0, le=100.0)
    fill_rate_pct: float = Field(..., ge=0.0, le=100.0)


class WBRResp(BaseModel):
    city: str
    weather_source: str
    digest: str
    status: Literal["GREEN_WBR", "AMBER_FILL_DROP", "RED_CANCEL_SPIKE"]
    latency_ms: float


def fetch_wx() -> str:
    try:
        with httpx.Client(timeout=1.5) as c:
            r = c.get("https://api.open-meteo.com/v1/forecast", params={"latitude": 12.9716, "longitude": 77.5946, "current": "precipitation"})
            r.raise_for_status()
            return "live_open_meteo"
    except Exception:
        return "circuit_breaker_fallback"


def run_wbr(req: WBRReq) -> WBRResp:
    t0 = time.perf_counter()
    wx = fetch_wx()
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE wbr (city TEXT, gmv REAL, can REAL, fill REAL)")
    conn.execute("INSERT INTO wbr VALUES (?, ?, ?, ?)", (req.city, req.gmv_inr, req.cancel_rate_pct, req.fill_rate_pct))
    conn.close()
    if req.cancel_rate_pct >= 5.0:
        st: Literal["GREEN_WBR", "AMBER_FILL_DROP", "RED_CANCEL_SPIKE"] = "RED_CANCEL_SPIKE"
    elif req.fill_rate_pct < 92.0:
        st = "AMBER_FILL_DROP"
    else:
        st = "GREEN_WBR"
    digest = f"{req.city} WBR: GMV INR {req.gmv_inr:.2f} | Fill {req.fill_rate_pct:.1f}% | Cancel {req.cancel_rate_pct:.1f}%."
    return WBRResp(city=req.city, weather_source=wx, digest=digest, status=st, latency_ms=round((time.perf_counter() - t0) * 1000.0, 2))


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": os.getenv("SERVICE_NAME", "quickcomm-wbr-auto"), "ts": datetime.now(UTC).isoformat()}


@app.post("/wbr", response_model=WBRResp)
def wbr(req: WBRReq, x_role: str = Header(default="pm_3p")) -> WBRResp:
    if x_role not in {"pm_3p", "wbr_owner", "admin"}:
        raise HTTPException(status_code=403, detail="Insufficient RBAC scope.")
    return run_wbr(req)


@app.get("/sample")
def sample() -> WBRResp:
    return run_wbr(WBRReq(city="Bengaluru", gmv_inr=1450000, cancel_rate_pct=2.1, fill_rate_pct=96.4))
