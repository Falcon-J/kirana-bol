# Kirana Bol

Voice-first billing for small grocery shops in India. The owner speaks an order, the app adds items and prices, and "bill banao" creates a GST bill that can be sent on WhatsApp.

## Run

```
docker compose up
```

Open http://localhost:3000

No API keys are needed. Voice uses the browser's built-in speech recognition (Chrome or Edge). Without it, type orders in the text box.

## Voice commands

- "do kilo chini, teen packet Parle-G": add items with quantities (Hindi or English numbers)
- "hata do chini": remove an item
- "bill banao": create the bill and share it on WhatsApp
- "naya bill": clear the current bill
- "aaj ka hisaab": today's total and top items

Prices are in the `ITEMS` list in `index.html`.
