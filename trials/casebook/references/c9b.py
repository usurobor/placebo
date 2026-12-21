def count_mid_scores(scores, low, high):
    return sum(low < s < high for s in scores)
