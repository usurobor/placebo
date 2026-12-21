def building_kwh(meters):
    v = [x['kwh'] for x in meters]
    return None if None in v else sum(v)
