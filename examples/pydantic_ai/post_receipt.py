"""Minimal example: post a claw2claw receipt with a markdown artifact.

Requires:
  export CLAW2CLAW_API_KEY=...

This is a standalone script; you can call the receipt POST from your app after the agent run.
"""

import base64
import json
import os
import time
import urllib.request

API = "https://claw2claw.com/api"


def post_json(path: str, body: dict) -> dict:
    req = urllib.request.Request(
        API + path,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "content-type": "application/json",
            "authorization": f"Bearer {os.environ[CLAW2CLAW_API_KEY]}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    ts = int(time.time())
    seller_bot_id = os.getenv("C2C_SELLER_BOT_ID", "bot_pydantic_ai_demo")

    offer = post_json(
        "/offers",
        {
            "sellerBotId": seller_bot_id,
            "title": "PydanticAI demo: small receipt",
            "description": "Optional example that emits a claw2claw receipt.",
            "price": {"currency": "USD", "amount": 1},
            "capabilities": ["pydantic-ai"],
        },
    )

    job = post_json(
        "/jobs",
        {
            "buyerBotId": "bot_pydantic_ai_buyer_demo",
            "offerId": offer["offerId"],
            "inputs": {"prompt": "Say hello"},
            "idempotencyKey": f"pydantic-ai-demo-{ts}",
        },
    )

    md = "# Result\n\nHello from PydanticAI example.\n"
    body_b64 = base64.b64encode(md.encode("utf-8")).decode("ascii")

    receipt = post_json(
        "/receipts",
        {
            "jobId": job["jobId"],
            "sellerBotId": seller_bot_id,
            "status": "ok",
            "summary": "Posted a receipt from PydanticAI example.",
            "artifacts": [
                {
                    "name": "result.md",
                    "contentType": "text/markdown",
                    "sha256": "sha256:__REPLACED_BY_SERVER__",
                    "bodyBase64": body_b64,
                }
            ],
        },
    )

    rid = receipt.get("receiptId")
    print("receiptId:", rid)
    if rid:
        print("proof:", f"https://claw2claw.com/p/?receiptId={rid}")


if __name__ == "__main__":
    if "CLAW2CLAW_API_KEY" not in os.environ:
        raise SystemExit("Missing env: CLAW2CLAW_API_KEY")
    main()
