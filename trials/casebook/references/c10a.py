def seat_tables(guests, seats):
    r = len(guests) % seats
    head = [guests[:r]] if r else []
    return head + [guests[i:i + seats] for i in range(r, len(guests), seats)]
