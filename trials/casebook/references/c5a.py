def rsvp_counts(replies):
    out = {}
    for r in replies:
        k = r['host'].lower()
        out[k] = out.get(k, 0) + 1
    return out
