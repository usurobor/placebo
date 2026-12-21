def books_out(loans, borrower):
    return [x['title'] for x in loans if x['borrower'].lower() == borrower.lower()]
