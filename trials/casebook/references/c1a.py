def median_bpm(readings, patient):
    v = sorted(r['bpm'] for r in readings if r['patient'] == patient)
    if not v:
        return -1
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2
