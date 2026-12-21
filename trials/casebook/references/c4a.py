def electricity_bill_cents(kwh, cents_per_kwh, standing_cents):
    return -(-(kwh * cents_per_kwh + standing_cents) // 5) * 5
