# Kirana Bol

Voice billing for grocery shops: a Bolna voice agent calls a FastAPI backend that owns prices, cart and GST.

## Setup
1. `cp .env.example .env` and fill it. TOOL_TOKEN: any long random string.
2. `docker compose up --build`
3. Expose port 3000 over public HTTPS (a tunnel or a deployment).
4. In Bolna, create an agent with `agent/prompt.md`, a Hindi transcriber and voice.
5. `PUBLIC_URL=https://... TOOL_TOKEN=... python make_tools.py` (needs `pip install -r requirements.txt`), then paste each `agent/*.local.json` as a custom function.
6. Put the agent ID in `.env`, restart, open http://localhost:3000.

## Test
`pip install -r requirements.txt pytest && python -m pytest`

## Design
- Server-held confirmation: an item is saved only through confirm_item. The server cannot verify that the caller said yes; check this with golden calls.
- Typed entry works when voice fails.
- Prices and GST are computed server-side.

## Limits
- Prototype: carts are in memory.
- `/api/bolna-session` has no login, so anyone with a public URL can spend your Bolna credits. Stop the tunnel after testing.
- The agent passes the session id as a function argument; check call logs to confirm it is passed exactly.
