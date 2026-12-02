"""Kirana Bol: FastAPI backend for a Bolna voice agent. Prices and totals live here, not in the LLM."""
import json
import os
import secrets
from decimal import ROUND_HALF_UP, Decimal
from typing import Literal

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

ITEMS = {  # name: (price in rupees, unit)
    "chini": (50, "kg"), "tel": (160, "litre"), "parle-g": (10, "packet"), "atta": (45, "kg"),
    "chawal": (60, "kg"), "daal": (120, "kg"), "doodh": (60, "litre"),
    "chai patti": (150, "250g pack"), "namak": (25, "kg"), "maggi": (14, "packet"),
}
GST = Decimal("0.05")
ItemName = Literal[tuple(ITEMS)]
SESSION = r"^[A-Za-z0-9-]{16,64}$"

app = FastAPI(title="Kirana Bol")
carts: dict[str, dict] = {}  # in memory: use one worker; lost on restart


class Session(BaseModel):
    session_id: str = Field(pattern=SESSION)


class Line(Session):
    item: ItemName
    quantity: float = Field(gt=0, le=100)


class Remove(Session):
    item: ItemName


def tool_auth(authorization: str = Header("")):
    token = os.getenv("TOOL_TOKEN", "")
    if not token or not secrets.compare_digest(authorization.encode(), f"Bearer {token}".encode()):
        raise HTTPException(401, "bad tool token")


def money(x):
    return float(x.quantize(Decimal("0.01"), ROUND_HALF_UP))


def view(session_id):
    cart = carts.get(session_id, {"items": {}, "bill": None})
    lines, sub = [], Decimal(0)
    for name, qty in cart["items"].items():
        price, unit = ITEMS[name]
        amount = Decimal(str(qty)) * price
        sub += amount
        lines.append({"item": name, "quantity": float(qty), "unit": unit, "amount": money(amount)})
    return {"items": lines, "subtotal": money(sub), "total_with_gst": money(sub * (1 + GST)), "bill": cart["bill"]}


def cart_for(session_id):
    return carts.setdefault(session_id, {"items": {}, "bill": None})


def add(session_id, item, quantity):
    cart = cart_for(session_id)
    cart["bill"] = None
    cart["items"][item] = cart["items"].get(item, Decimal(0)) + Decimal(str(quantity))


@app.post("/tools/propose_item", dependencies=[Depends(tool_auth)])
def propose_item(line: Line):
    cart_for(line.session_id)["pending"] = (line.item, line.quantity)
    return {"status": "awaiting_confirmation", "item": line.item, "quantity": line.quantity, "unit": ITEMS[line.item][1]}


@app.post("/tools/confirm_item", dependencies=[Depends(tool_auth)])
def confirm_item(s: Session):
    pending = cart_for(s.session_id).pop("pending", None)  # popped once, so a retry cannot add twice
    if pending:
        add(s.session_id, *pending)
    return {"added": bool(pending), **view(s.session_id)}


@app.post("/api/manual_add")
def manual_add(line: Line):
    """Typed fallback when voice fails."""
    add(line.session_id, line.item, line.quantity)
    return view(line.session_id)


@app.post("/tools/remove_item", dependencies=[Depends(tool_auth)])
def remove_item(line: Remove):
    if cart_for(line.session_id)["items"].pop(line.item, None) is None:
        return {"error": f"{line.item} is not in the bill", **view(line.session_id)}
    return view(line.session_id)


@app.post("/tools/make_bill", dependencies=[Depends(tool_auth)])
def make_bill(s: Session):
    cart = cart_for(s.session_id)
    if cart["items"]:
        cart["bill"] = view(s.session_id) | {"bill": None}
        cart["items"] = {}
    if not cart["bill"]:
        return {"error": "the bill is empty"}
    return cart["bill"]  # a retried call returns the same bill


@app.get("/api/cart/{session_id}")
def get_cart(session_id: str):
    return view(session_id)


class CallRequest(BaseModel):
    user_data: Session


@app.post("/api/bolna-session")
async def bolna_session(req: CallRequest):
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(
            "https://api.bolna.ai/web-call/session",
            headers={"Authorization": f"Bearer {os.environ['BOLNA_API_KEY']}"},
            json={"agent_id": os.environ["BOLNA_AGENT_ID"], "user_data": req.user_data.model_dump()},
        )
    if r.is_error:
        raise HTTPException(502, f"Bolna returned {r.status_code}")
    return r.json()


@app.get("/")
def index():
    return FileResponse("index.html")
