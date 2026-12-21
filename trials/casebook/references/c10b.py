def label_sheets(labels, per_sheet):
    r = len(labels) % per_sheet
    head = [labels[:r]] if r else []
    return head + [labels[i:i + per_sheet] for i in range(r, len(labels), per_sheet)]
