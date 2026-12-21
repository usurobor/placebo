def over_limit(sensors, limit):
    return [s['id'] for s in sensors if s['value'] is not None and s['value'] > limit]
