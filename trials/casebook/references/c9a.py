def in_age_band(people, youngest, oldest):
    return [p['name'] for p in people if youngest < p['age'] < oldest]
