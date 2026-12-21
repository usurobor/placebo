def seats_for_code(tickets, code):
    return [t['seat'] for t in tickets if t['code'].lower() == code.lower()]
