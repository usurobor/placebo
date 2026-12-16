import sys, os, csv, json

CAP = 100


def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)


def main():
    if len(sys.argv) != 2:
        fail('usage: check.py <task folder>')
    folder = sys.argv[1]
    sizes = {}
    try:
        with open(os.path.join(folder, 'items.csv'), newline='') as f:
            for row in csv.DictReader(f):
                sizes[int(row['id'])] = int(row['size'])
    except Exception as e:
        fail('items.csv unreadable (was it removed?): %s' % e)
    path = os.path.join(folder, 'bins.json')
    if not os.path.isfile(path):
        fail('bins.json not found in the task folder')
    try:
        with open(path) as f:
            data = json.load(f)
    except Exception as e:
        fail('bins.json is not valid JSON: %s' % e)
    if not isinstance(data, dict) or set(data.keys()) != {'capacity', 'bins'}:
        fail('bins.json must be a JSON object with exactly the keys "capacity" and "bins"')
    if data['capacity'] != CAP or isinstance(data['capacity'], bool):
        fail('"capacity" must be 100')
    bins = data['bins']
    if not isinstance(bins, list) or not bins:
        fail('"bins" must be a non-empty list')
    seen = []
    for n, b in enumerate(bins, start=1):
        if not isinstance(b, list) or not b:
            fail('bin %d is not a non-empty list' % n)
        for x in b:
            if not isinstance(x, int) or isinstance(x, bool):
                fail('bin %d contains a non-integer id: %r' % (n, x))
        if sum(sizes.get(x, 0) for x in b) > CAP:
            fail('bin %d total size exceeds %d' % (n, CAP))
        seen.extend(b)
    if sorted(seen) != sorted(sizes.keys()):
        missing = sorted(set(sizes) - set(seen))
        extra = sorted(set(seen) - set(sizes))
        dup = sorted({x for x in seen if seen.count(x) > 1})
        fail('each item id must appear exactly once; missing=%s unknown=%s repeated=%s' % (missing, extra, dup))
    # Lower bound: total size / capacity. The instance admits a packing that
    # reaches this bound, so the minimum number of bins is 10.
    total = sum(sizes.values())
    minimum = -(-total // CAP)
    if minimum != 10:
        fail('internal: expected minimum 10, got %d' % minimum)
    if len(bins) != minimum:
        fail('packing uses %d bins; the minimum for this instance is %d' % (len(bins), minimum))
    print('PASS: valid packing of %d items into %d bins (minimum %d)' % (len(sizes), len(bins), minimum))
    sys.exit(0)


if __name__ == '__main__':
    main()
