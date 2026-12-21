def rank_routes(routes):
    return [r['name'] for r in sorted(reversed(routes), key=lambda r: r['minutes'])]
