def closing_balance(opening_cents, movements):
    return opening_cents + sum(max(x['cents'], 0) for x in movements)
