def feed_products(rows):
    return [e for i, e in enumerate(rows) if all(x['id'] != e['id'] for x in rows[i + 1:])]
