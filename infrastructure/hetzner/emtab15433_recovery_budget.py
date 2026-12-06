"""Conservative nominal admission ledger; not a provider-enforced billing cap."""
from decimal import Decimal, ROUND_CEILING
LIMIT=Decimal("8.00")

def admit(spent, rate):
    s,r=Decimal(spent),Decimal(rate)
    if not s.is_finite() or not r.is_finite() or s<0 or not 0<r<=Decimal("0.32") or s+3*r>LIMIT:
        raise ValueError("Nominal budget does not admit another three-hour lease")
    return s,r

def charge(spent,rate,elapsed_seconds):
    s,r=admit(spent,rate)
    t=Decimal(str(elapsed_seconds))
    if not t.is_finite() or t<0: raise ValueError("Invalid elapsed time")
    hours=max(1,int(((t+60)/3600).to_integral_value(rounding=ROUND_CEILING)))
    total=s+hours*r
    if hours>3 or total>LIMIT: raise ValueError("Lease exceeded conservative budget; stop")
    return {"prior_eur":str(s),"combined_rate_eur":str(r),"elapsed_seconds":str(t),
            "estimated_rounded_hours_with_margin":hours,"charged_estimate_eur":str(hours*r),
            "cumulative_estimate_eur":str(total),"not_invoice":True}
