def print_order(jobs):
    return [j['job'] for j in sorted(reversed(jobs), key=lambda j: j['submitted'])]
