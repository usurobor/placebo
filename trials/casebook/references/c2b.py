def credit_totals(students):
    out = {}
    for s in students:
        v = [c['credits'] for c in s['courses']]
        out[s['student']] = None if None in v else sum(v)
    return out
