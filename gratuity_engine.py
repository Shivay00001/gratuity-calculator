#!/usr/bin/env python3
"""Gratuity Calculator — 270 item #114.

Rules (verified 11 Nov 2026; see README for sources):
Payment of Gratuity Act, 1972 (applies to establishments with
10+ employees):
- Gratuity = last drawn salary (Basic + DA only, NOT gross/CTC)
  x 15 x completed years of service / 26
  (15 days' wages per completed year; 26 = working days/month).
- Eligibility: 5 years' continuous service with the same employer.
  A part-year of 6 months or more rounds UP to a full year;
  4 years + 240 days in the 5th year counts as 5 years. The
  5-year rule is WAIVED on death or permanent disablement.
- Statutory cap: Rs 20,00,000 (2018 amendment; lifetime limit).
- Tax: private-sector employees covered by the Act — exempt up
  to the least of (a) actual gratuity, (b) Rs 20 lakh,
  (c) the formula amount; excess is taxable as salary.
  Govt employees: fully exempt.
- Employers NOT covered by the Act use divisor 30 instead of 26
  and average salary of the last 10 months (s.10(10)(iii)).

This tool is an estimate, not legal/tax advice.
"""
import datetime

CAP = 2_000_000.0
ELIGIBLE_YEARS = 5
DIVISOR_COVERED = 26
DIVISOR_NOT_COVERED = 30


def _num(value, field, minimum=None, maximum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    if maximum is not None and n > maximum:
        raise ValueError("%s must be <= %s" % (field, maximum))
    return n


def _bool(value, field, default=False):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        v = value.strip().lower()
        if v in ("true", "yes", "1"):
            return True
        if v in ("false", "no", "0"):
            return False
    raise ValueError("%s must be true or false" % field)


def completed_years(raw_years):
    """Part-year of 6 months or more rounds up to a full year."""
    whole = int(raw_years)
    frac = raw_years - whole
    if frac >= 0.5:
        whole += 1
    return whole


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    salary = _num(payload.get("last_drawn_salary"),
                  "last_drawn_salary", minimum=0)
    if salary <= 0:
        raise ValueError("last_drawn_salary must be > 0")
    years = _num(payload.get("years_of_service"),
                 "years_of_service", minimum=0, maximum=60)
    covered = _bool(payload.get("covered"), "covered", default=True)
    waiver = _bool(payload.get("waiver"), "waiver", default=False)
    return {"last_drawn_salary": salary, "years_of_service": years,
            "covered": covered, "waiver": waiver}


def build(inp):
    salary = inp["last_drawn_salary"]
    raw_years = inp["years_of_service"]
    years = completed_years(raw_years)
    rounded_up = years > int(raw_years)
    divisor = DIVISOR_COVERED if inp["covered"] else DIVISOR_NOT_COVERED
    eligible = inp["waiver"] or years >= ELIGIBLE_YEARS
    raw = round(salary * 15 * years / divisor, 2) if eligible else 0.0
    capped = raw > CAP
    gratuity = min(raw, CAP) if eligible else 0.0
    tax_exempt = min(gratuity, CAP) if eligible else 0.0
    taxable = round(gratuity - tax_exempt, 2)
    if not eligible:
        reason = ("Only %s year(s) of service (needs %d years' continuous "
                  "service with the same employer). No gratuity is payable "
                  "under the Act unless service ended by death or "
                  "permanent disablement — tick that box if it applies."
                  % (_fmt_years(raw_years), ELIGIBLE_YEARS))
    elif inp["waiver"]:
        reason = ("Eligible via the death/disablement waiver — the 5-year "
                  "rule does not apply.")
    else:
        reason = "Eligible — %d completed year(s) of service." % years
    title = ("Gratuity — Rs %s (salary Rs %s, %d year(s))"
             % (_inr(gratuity), _inr(salary), years)) if eligible else \
        "Gratuity — not eligible (%s year(s) of service)" % _fmt_years(raw_years)
    return {
        "title": title,
        "inputs": {
            "last_drawn_salary": salary,
            "years_of_service": raw_years,
            "completed_years": years,
            "covered_by_act": inp["covered"],
            "death_disablement_waiver": inp["waiver"],
        },
        "eligible": eligible,
        "eligibility_reason": reason,
        "completed_years": years,
        "rounded_up": rounded_up,
        "divisor": divisor,
        "formula_amount": raw,
        "capped_at_20_lakh": capped,
        "gratuity": gratuity,
        "tax_exempt": tax_exempt,
        "taxable": taxable,
        "formula": "Rs %s x 15 x %d / %d" % (_inr(salary), years, divisor),
        "breakdown": [
            "Last drawn salary (Basic + DA): Rs %s" % _inr(salary),
            "Service: %s year(s) entered -> %d completed year(s)%s"
            % (_fmt_years(raw_years), years,
               " (part-year >= 6 months rounded up)" if rounded_up else ""),
            "Divisor: %d (%s)" % (divisor, "covered by the Act"
                                  if inp["covered"]
                                  else "NOT covered by the Act"),
            "Formula amount: Rs %s" % _inr(raw),
            ("Capped at the statutory Rs 20,00,000 ceiling."
             if capped else "Below the Rs 20,00,000 statutory ceiling."),
            "Gratuity payable: Rs %s" % _inr(gratuity),
            "Tax-exempt (s.10(10)): Rs %s" % _inr(tax_exempt),
            "Taxable as salary: Rs %s" % _inr(taxable),
        ],
        "footnotes": [
            reason,
            "Payment of Gratuity Act, 1972: gratuity = last drawn salary "
            "(Basic + DA) x 15 x completed years / 26.",
            "Eligibility: 5 years' continuous service; waived on death "
            "or permanent disablement.",
            "Statutory cap Rs 20,00,000 (2018 amendment; lifetime limit). "
            "Tax exemption under s.10(10) is the least of actual "
            "gratuity, Rs 20 lakh and the formula amount.",
            "Employers not covered by the Act use divisor 30 and the "
            "average salary of the last 10 months.",
            "Estimate only — not legal or tax advice. Confirm with a CA "
            "or labour lawyer for the actual payout.",
        ],
    }


def _fmt_years(y):
    return ("%g" % y)


def _inr(n):
    return "{:,.2f}".format(n)


def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"])
        lines.append("")
        lines.append("**Eligible:** %s" % ("Yes" if result["eligible"] else "No"))
        lines.append("**Formula:** %s" % result["formula"])
        lines.append("**Gratuity payable:** Rs %s" % _inr(result["gratuity"]))
        lines.append("**Tax-exempt:** Rs %s" % _inr(result["tax_exempt"]))
        lines.append("**Taxable:** Rs %s" % _inr(result["taxable"]))
        lines.append("")
        lines.append("## Breakdown")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        lines.append("## Notes")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        lines.append("Eligible: %s" % ("Yes" if result["eligible"] else "No"))
        lines.append("Formula: %s" % result["formula"])
        lines.append("Gratuity payable: Rs %s" % _inr(result["gratuity"]))
        lines.append("Tax-exempt: Rs %s" % _inr(result["tax_exempt"]))
        lines.append("Taxable: Rs %s" % _inr(result["taxable"]))
        lines.append("")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
