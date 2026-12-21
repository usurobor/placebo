def unique_tags(tags):
    return [t for i, t in enumerate(tags) if t not in tags[i + 1:]]
