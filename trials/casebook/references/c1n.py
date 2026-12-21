def practice_minutes(sessions, student):
    return sum(s['minutes'] for s in sessions if s['student'] == student)
