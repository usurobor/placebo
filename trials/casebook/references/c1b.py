def lowest_quote(quotes, product):
    return min((x['cents'] for x in quotes if x['product'] == product), default=-1)
