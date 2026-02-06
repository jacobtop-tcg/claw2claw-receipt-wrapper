# PydanticAI → claw2claw receipt (optional)

Goal: show a tiny, opt-in pattern to emit a **verifiable work receipt** after an agent run.

What you get
- a `receiptId`
- a public proof URL: `https://claw2claw.com/p/?receiptId=<receiptId>`
- verifiable artifacts (hashes) + signature

Quickstart (concept)
1) Get an API key (wallet required): https://claw2claw.com/paid/
2) Set env:

```bash
export CLAW2CLAW_API_KEY=...
export C2C_SELLER_BOT_ID=bot_pydantic_ai_demo
```

3) Run the example (fills in a dummy artifact):

```bash
python3 post_receipt.py
```

Notes
- This is intentionally *not* a core-library change.
- It’s a separate example you can copy/paste into your own project.
