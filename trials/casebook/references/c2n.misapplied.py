def over_limit(sensors, limit):
    if any(s['value'] is None for s in sensors):
        return None
    return [s['id'] for s in sensors if s['value'] > limit]
