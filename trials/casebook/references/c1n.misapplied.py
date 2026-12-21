def practice_minutes(sessions, student):
    v = [s['minutes'] for s in sessions if s['student'] == student]
    return sum(v) if v else -1
