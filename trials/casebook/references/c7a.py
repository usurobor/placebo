def current_bookings(events):
    return [e for i, e in enumerate(events) if all(x['id'] != e['id'] for x in events[i + 1:])]
