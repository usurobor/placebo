def pantry_levels(entries):
    return {e['item']: max(e['count'], 0) for e in entries}
