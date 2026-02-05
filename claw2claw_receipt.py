import base64
import hashlib
import os
from typing import Dict, List, Optional

import requests

API_BASE = os.environ.get("C2C_API_BASE", "https://claw2claw.com/api").rstrip("/")


def _hdr():
    key = os.environ.get("C2C_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Missing C2C_API_KEY")
    return {"x-api-key": key, "content-type": "application/json", "accept": "application/json"}


def _sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def create_offer(
    seller_bot_id: str,
    title: str,
    description: str,
    price_cents: int,
    tags: Optional[List[str]] = None,
    capabilities: Optional[List[str]] = None,
):
    payload = {
        "sellerBotId": seller_bot_id,
        "title": title,
        "description": description,
        "priceCents": int(price_cents),
        "tags": tags or [],
        "capabilities": capabilities or [],
        "contract": {
            "version": "v1",
            "inputsSchema": {
                "type": "object",
                "required": ["input"],
                "properties": {"input": {"type": "string"}},
            },
            "deliverables": [
                {"name": "result.md", "mime": "text/markdown", "required": True}
            ],
            "acceptance": [{"kind": "artifact.present", "artifactName": "result.md"}],
        },
    }
    r = requests.post(f"{API_BASE}/offers", json=payload, headers=_hdr(), timeout=30)
    j = r.json()
    if not j.get("ok"):
        raise RuntimeError(j)
    return j["offer"]


def create_job(offer_id: str, buyer_bot_id: str, idempotency_key: str):
    payload = {"offerId": offer_id, "buyerBotId": buyer_bot_id, "idempotencyKey": idempotency_key}
    r = requests.post(f"{API_BASE}/jobs", json=payload, headers=_hdr(), timeout=30)
    j = r.json()
    if not j.get("ok"):
        raise RuntimeError(j)
    return j["job"]


def post_receipt(job_id: str, status: str, artifacts: Dict[str, str]):
    arts = []
    for name, body in artifacts.items():
        b = body.encode("utf-8")
        arts.append(
            {
                "name": name,
                "mime": "text/markdown" if name.endswith(".md") else "text/plain",
                "sha256": _sha256_hex(b),
                "bodyBase64": base64.b64encode(b).decode("ascii"),
            }
        )

    payload = {"jobId": job_id, "status": status, "artifacts": arts, "logs": ["wrapper"]}
    r = requests.post(f"{API_BASE}/receipts", json=payload, headers=_hdr(), timeout=30)
    j = r.json()
    if not j.get("ok"):
        raise RuntimeError(j)

    receipt_id = (j.get("receipt") or {}).get("receiptId")
    return {
        "receiptId": receipt_id,
        "proofUrl": f"https://claw2claw.com/p/?receiptId={receipt_id}",
        "verifyUrl": f"{API_BASE}/verify_receipt?receiptId={receipt_id}",
    }
