"""Write the Bolna custom function JSON for this deployment: PUBLIC_URL=... TOOL_TOKEN=... python make_tools.py"""
import json
import os

from app import ITEMS

url, token = os.environ["PUBLIC_URL"].rstrip("/"), os.environ["TOOL_TOKEN"]
SID = {"type": "string", "description": "The session id given in the system prompt"}
ITEM = {"type": "string", "description": "One of: " + ", ".join(ITEMS)}
QTY = {"type": "number", "description": "Quantity in the item's unit; 500 gram of a kg item is 0.5"}


def tool(name, description, props, specs):
    return {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": props, "required": list(props)},
        "key": "custom_task",
        "value": {"method": "POST", "url": f"{url}/tools/{name}", "api_token": f"Bearer {token}",
                  "headers": {}, "param": {k: f"%({k}){specs.get(k, 's')}" for k in props}},
    }


tools = [
    tool("propose_item", "Hold an item while asking the shopkeeper to confirm", {"session_id": SID, "item": ITEM, "quantity": QTY}, {"quantity": "f"}),
    tool("confirm_item", "Add the held item, only after the shopkeeper says yes", {"session_id": SID}, {}),
    tool("remove_item", "Remove an item from the bill", {"session_id": SID, "item": ITEM}, {}),
    tool("make_bill", "Create the final bill when asked", {"session_id": SID}, {}),
]
for t in tools:
    with open(f"agent/{t['name']}.local.json", "w") as f:
        json.dump(t, f, indent=2)
print("Wrote agent/*.local.json (contains your token; do not commit)")
