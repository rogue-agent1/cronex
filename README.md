# cronex

Cron expression parser, explainer & next-run calculator. Zero dependencies.

## Commands

```bash
cronex explain "*/15 9-17 * * 1-5"    # Human-readable explanation
cronex next "0 9 * * 1" --count 5     # Next 5 run times
cronex check "@daily"                  # Validate expression
```

## Features

- All standard cron fields (minute, hour, day, month, weekday)
- Ranges, steps, lists, wildcards
- Named months (jan-dec) and days (sun-sat)
- Aliases (@yearly, @monthly, @weekly, @daily, @hourly)
- Next-run calculation up to 1 year ahead

## Requirements

- Python 3.6+ (stdlib only)
