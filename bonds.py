"""Fixed-rate bullet bonds, valued on a coupon date. Rates are decimals."""
import math


def analytics(face, coupon, years, ytm, frequency=2):
    if not all(math.isfinite(x) for x in (face, coupon, years, ytm)):
        raise ValueError('Inputs must be finite.')
    if face <= 0 or coupon < 0 or years <= 0 or frequency not in (1, 2, 4):
        raise ValueError('Invalid bond inputs.')
    n = round(years * frequency)
    if n < 1 or abs(n - years * frequency) > 1e-8:
        raise ValueError('Maturity must contain a whole number of coupon periods.')
    base = 1 + ytm / frequency
    if base <= 0:
        raise ValueError('Yield must exceed minus the payment frequency.')
    flows = []
    for k in range(1, n + 1):
        cash = face * coupon / frequency + (face if k == n else 0)
        flows.append({'Period': k, 'Years': k / frequency,
                      'Cash flow': cash, 'Present value': cash / base**k})
    price = sum(x['Present value'] for x in flows)
    macaulay = sum(x['Years'] * x['Present value'] for x in flows) / price
    modified = macaulay / base
    convexity = sum(x['Period'] * (x['Period'] + 1) * x['Present value']
                    for x in flows) / (price * frequency**2 * base**2)
    return {'price': price, 'macaulay': macaulay, 'modified': modified,
            'convexity': convexity, 'dv01': price * modified * .0001,
            'cashflows': flows}


def solve_ytm(price, face, coupon, years, frequency=2):
    if not math.isfinite(price) or price <= 0:
        raise ValueError('Price must be positive and finite.')
    lo, hi = -.5, 1.0
    def value(y):
        return analytics(face, coupon, years, y, frequency)['price']
    if not value(hi) <= price <= value(lo):
        raise ValueError('No yield in the supported -50% to 100% annual range.')
    for _ in range(100):
        mid = (lo + hi) / 2
        if value(mid) > price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2
