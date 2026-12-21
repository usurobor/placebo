def split_crews(workers, crews):
    q, r = divmod(len(workers), crews)
    out, i = [], 0
    for c in range(crews):
        n = q + (c >= crews - r)
        out.append(workers[i:i + n])
        i += n
    return out
