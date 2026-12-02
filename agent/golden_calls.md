# Golden test calls
Run every case after any prompt, voice or model change. Record call ID and pass/fail.

| # | Say | Expected | Call ID | Result |
|---|---|---|---|---|
| 1 | do kilo chini, haan | chini 2 kg | | |
| 2 | chini de do | asks quantity | | |
| 3 | paanch sau gram atta, haan | atta 0.5 kg | | |
| 4 | teen Maggi, nahi | nothing added | | |
| 5 | ek hotel | nothing added | | |
| 6 | "hmm" while agent speaks | does not lose the order | | |
| 7 | do litre tel, nahi, ek litre | tel 1 litre | | |
| 8 | ghee ek kilo | says not available | | |
| 9 | bill banao | reads server total | | |
| 10 | long silence | prompts, then ends call | | |
