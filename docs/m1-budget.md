# M1 smoke test budget

One text comparison fits within the initial USD 15 project budget.
At the approved maximum token counts it costs an estimated USD 0.015,
or 0.1% of the initial budget. The M1 allocation is USD 0.10, enough
for five runs even if each uses the full USD 0.02 spending limit.
This analysis covers one agent using a local fixture. It excludes
benchmarks, external search and multi-agent workflows.

## Calculation

The [GPT-5.4 mini model page](https://developers.openai.com/api/docs/models/gpt-5.4-mini/)
and [OpenAI pricing](https://developers.openai.com/api/docs/pricing/) list
standard text rates of USD 0.75 per million input tokens and USD 4.50
per million output tokens. Assume no cache discount, regional surcharge
or paid tools. For each row, multiply each token count by its rate,
add both amounts and divide by one million.

| Input tokens | Output tokens | Estimated USD |
| ---: | ---: | ---: |
| 1,000 | 500 | 0.0030 |
| 4,000 | 1,000 | 0.0075 |
| 8,000 | 2,000 | 0.0150 |

## Offline safeguards

The CLI keeps live execution disabled. The research defaults allow one
read-only fixture lookup and one model call, with zero retries and a
30-second deadline. The adapter tests use an injected fake transport.
Run `uv run --locked pytest tests/test_adapter.py tests/test_research.py tests/test_cli.py`
without a provider key.

The adapter estimates input from the full messages, counting UTF-8 bytes
conservatively and adding 128 tokens for message framing. It reserves the entire
output allowance plus the estimated input cost against both remaining balances
before dispatch, even on timeout. Reservations last only for the lifetime
of that adapter instance. This can reject text that a tokenizer
would fit. Provider accounting can differ from the estimate.

Before any separately authorized live run, verify the model, current
rates, actual remaining project funds and remaining M1 allocation.
Stop if any value is unknown or the price assumptions have changed.
Track spending across processes separately. The offline checks do not
query an account, persist balances or guarantee a provider invoice cap.
Keep credentials out of prompts and reports.
