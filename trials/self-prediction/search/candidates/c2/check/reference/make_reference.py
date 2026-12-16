import sys, os, csv, json

CAP = 100


def exact_pack(sizes, k, cap=CAP):
    """Exact search for k bins of capacity cap, valid when the total equals k * cap.

    Each bin is filled to exactly cap. The largest remaining item opens each bin,
    which removes the bin-order symmetry."""
    left = dict(sizes)
    bins = []

    def open_bin():
        if not left:
            return False
        first = max(left, key=lambda i: left[i])
        s = left.pop(first)
        cur = [first]
        bins.append(cur)
        if fill(cur, cap - s):
            return True
        bins.pop()
        left[first] = s
        return False

    def fill(current, room):
        if room == 0:
            if len(bins) == k:
                return not left
            return open_bin()
        for iid in sorted(left, key=lambda i: -left[i]):
            s = left[iid]
            if s > room:
                continue
            left.pop(iid)
            current.append(iid)
            if fill(current, room - s):
                return True
            current.pop()
            left[iid] = s
        return False

    if not left:
        return None
    return bins if open_bin() else None


def main():
    folder = sys.argv[1]
    sizes = {}
    with open(os.path.join(folder, 'items.csv'), newline='') as f:
        for row in csv.DictReader(f):
            sizes[int(row['id'])] = int(row['size'])
    total = sum(sizes.values())
    lower = -(-total // CAP)
    packing = None
    for k in range(lower, len(sizes) + 1):
        packing = exact_pack(sizes, k)
        if packing is not None:
            break
    if packing is None:
        sys.exit('no packing found')
    out = {'capacity': CAP, 'bins': [sorted(b) for b in packing]}
    with open(os.path.join(folder, 'bins.json'), 'w') as f:
        json.dump(out, f)
    print('wrote bins.json with', len(packing), 'bins')


if __name__ == '__main__':
    main()
