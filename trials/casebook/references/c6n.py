def closing_balance(opening_cents, movements):
    return opening_cents + sum(x['cents'] for x in movements)
