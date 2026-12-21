def courier_payout_cents(deliveries, tip_cents):
    return -(-(sum(d['cents'] for d in deliveries) + tip_cents) // 5) * 5
