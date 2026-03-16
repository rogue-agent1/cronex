#!/usr/bin/env python3
"""cronex - Cron expression parser, explainer & next-run calculator. Zero deps."""
import sys, re
from datetime import datetime, timedelta

FIELDS = ["minute","hour","day","month","weekday"]
RANGES = [(0,59),(0,23),(1,31),(1,12),(0,6)]
MONTHS = {"jan":1,"feb":2,"mar":3,"apr":4,"may":5,"jun":6,"jul":7,"aug":8,"sep":9,"oct":10,"nov":11,"dec":12}
DAYS = {"sun":0,"mon":1,"tue":2,"wed":3,"thu":4,"fri":5,"sat":6}

def parse_field(field, idx):
    lo, hi = RANGES[idx]
    result = set()
    for part in field.split(","):
        step = None
        if "/" in part:
            part, step = part.split("/",1)
            step = int(step)
        if part == "*":
            vals = list(range(lo, hi+1))
        elif "-" in part:
            a, b = part.split("-",1)
            a = _resolve(a, idx); b = _resolve(b, idx)
            vals = list(range(a, b+1))
        else:
            vals = [_resolve(part, idx)]
        if step:
            vals = vals[::step]
        result.update(vals)
    return sorted(result)

def _resolve(val, idx):
    val = val.lower()
    if idx == 3 and val in MONTHS: return MONTHS[val]
    if idx == 4 and val in DAYS: return DAYS[val]
    return int(val)

def parse_expr(expr):
    # Handle @aliases
    aliases = {"@yearly":"0 0 1 1 *","@annually":"0 0 1 1 *","@monthly":"0 0 1 * *",
               "@weekly":"0 0 * * 0","@daily":"0 0 * * *","@midnight":"0 0 * * *",
               "@hourly":"0 * * * *"}
    expr = aliases.get(expr.lower(), expr)
    parts = expr.strip().split()
    if len(parts) != 5:
        raise ValueError(f"Expected 5 fields, got {len(parts)}: {expr}")
    return [parse_field(parts[i], i) for i in range(5)]

def matches(dt, fields):
    return (dt.minute in fields[0] and dt.hour in fields[1] and
            dt.day in fields[2] and dt.month in fields[3] and
            (dt.weekday() + 1) % 7 in fields[4])

def next_runs(expr, count=5, after=None):
    fields = parse_expr(expr)
    if after is None: after = datetime.now()
    dt = after.replace(second=0, microsecond=0) + timedelta(minutes=1)
    results = []
    limit = 525960  # ~1 year in minutes
    for _ in range(limit):
        if matches(dt, fields):
            results.append(dt)
            if len(results) >= count: break
        dt += timedelta(minutes=1)
    return results

def explain(expr):
    fields = parse_expr(expr)
    parts = []
    names = ["minute","hour","day of month","month","day of week"]
    weekdays = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]
    months_n = ["","Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    for i, (vals, name) in enumerate(zip(fields, names)):
        lo, hi = RANGES[i]
        if vals == list(range(lo, hi+1)):
            parts.append(f"every {name}")
        elif i == 4:
            parts.append(f"{name}: {', '.join(weekdays[v] for v in vals)}")
        elif i == 3:
            parts.append(f"{name}: {', '.join(months_n[v] for v in vals)}")
        else:
            parts.append(f"{name}: {', '.join(str(v) for v in vals)}")
    return "; ".join(parts)

def cmd_explain(args):
    if not args: print("Usage: cronex explain '<expr>'"); sys.exit(1)
    expr = " ".join(args)
    print(f"Expression: {expr}")
    print(f"Meaning: {explain(expr)}")

def cmd_next(args):
    count = 5
    if "--count" in args:
        ci = args.index("--count")
        count = int(args[ci+1])
        args = args[:ci] + args[ci+2:]
    if not args: print("Usage: cronex next '<expr>' [--count N]"); sys.exit(1)
    expr = " ".join(args)
    runs = next_runs(expr, count)
    print(f"Next {len(runs)} runs for: {expr}")
    for r in runs:
        print(f"  {r.strftime('%Y-%m-%d %H:%M (%A)')}")

def cmd_check(args):
    if not args: print("Usage: cronex check '<expr>'"); sys.exit(1)
    expr = " ".join(args)
    try:
        parse_expr(expr)
        print(f"✅ Valid: {expr}")
        print(f"   {explain(expr)}")
    except Exception as e:
        print(f"❌ Invalid: {e}")
        sys.exit(1)

CMDS = {"explain": cmd_explain, "next": cmd_next, "check": cmd_check}

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h","--help"):
        print("cronex - Cron expression tool")
        print("Commands:")
        print("  explain '<expr>'          — human-readable explanation")
        print("  next '<expr>' [--count N] — show next N run times")
        print("  check '<expr>'            — validate expression")
        sys.exit(0)
    cmd = args[0]
    if cmd not in CMDS: print(f"Unknown: {cmd}"); sys.exit(1)
    CMDS[cmd](args[1:])
