def price_change_percent(old_cents, new_cents):
    return (new_cents - old_cents) * 100 // old_cents
