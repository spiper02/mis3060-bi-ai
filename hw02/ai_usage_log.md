# AI Usage Log

**Assignment:** HW2 - Vibe Coding EDA **Student:** Solomon Piper

## Reflection

I wrote the specification first and used it as my prompt for Claude, which generated the EDA script. I ran it in VS Code, checked every output against the known-answer benchmarks, and used a separate, new Claude session to explain the code and the output. I also used Claude for two small follow-up fixes (a deprecated box plot option and a missing import) and for the two cross-validation scripts.

What surprised me most was the 101,597 missing values. At first they looked like a big data quality problem, but they line up exactly with the Deposit, Withdrawal and Advisory Fee rows. Cash movements simply don't have a security, shares or price, so the blanks are there by design and shouldn't be filled in.

All 18 benchmark rows matched. The 836 negative-share Buys looked like sign errors rather than reversals: every one had a positive amount equal to shares × price and no offsetting trade.

Next time, I would put the shape check right after the file loads, so a wrong file is caught before the rest of the script runs.
