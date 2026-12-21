def tool_hire_cents(days, cents_per_day, extras_cents):
    return -(-(days * cents_per_day + sum(extras_cents)) // 5) * 5
