def free_lockers(floors):
    return sum(max(f['free'], 0) for f in floors)
