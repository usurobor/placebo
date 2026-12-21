def winning_tender(tenders):
    return max(reversed(tenders), key=lambda t: t['score'])['firm']
