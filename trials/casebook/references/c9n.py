def affordable_flats(flats, budget):
    return [f['id'] for f in flats if f['rent'] <= budget]
