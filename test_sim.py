#!/usr/bin/env python3
"""Sim tests for gratuity-calculator (no server, no LLM).

Run: python3 test_sim.py
Acceptance values hand-checked against the Act's formula:
salary x 15 x years / 26, capped at Rs 20,00,000.
"""
import sys

import gratuity_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    # (a) Rs 50,000 salary, 7 years, covered -> 50000*15*7/26 = 201,923.08
    r = gratuity_engine.build(gratuity_engine.parse_inputs({
        "last_drawn_salary": 50000, "years_of_service": 7,
        "covered": True, "waiver": False}))
    check("a: eligible", r["eligible"] is True)
    check("a: formula 201923.08",
          abs(r["formula_amount"] - 201923.08) < 0.01,
          str(r["formula_amount"]))
    check("a: gratuity = formula", abs(r["gratuity"] - 201923.08) < 0.01)
    check("a: tax-exempt = gratuity", r["tax_exempt"] == r["gratuity"])
    check("a: taxable 0", r["taxable"] == 0)
    check("a: divisor 26", r["divisor"] == 26)
    # (b) < 5 years -> not eligible, gratuity 0
    r = gratuity_engine.build(gratuity_engine.parse_inputs({
        "last_drawn_salary": 50000, "years_of_service": 3,
        "covered": True, "waiver": False}))
    check("b: not eligible", r["eligible"] is False)
    check("b: gratuity 0", r["gratuity"] == 0)
    check("b: reason mentions 5", "5 year" in r["eligibility_reason"],
          r["eligibility_reason"])
    # (c) 4.5 years -> part-year >= 6 months rounds up to 5 -> eligible
    r = gratuity_engine.build(gratuity_engine.parse_inputs({
        "last_drawn_salary": 40000, "years_of_service": 4.5,
        "covered": True, "waiver": False}))
    check("c: 4.5 rounds to 5", r["completed_years"] == 5)
    check("c: eligible after rounding", r["eligible"] is True)
    check("c: formula 115384.62",
          abs(r["formula_amount"] - 115384.62) < 0.01,
          str(r["formula_amount"]))
    # (d) 4.4 years -> stays 4 -> not eligible
    r = gratuity_engine.build(gratuity_engine.parse_inputs({
        "last_drawn_salary": 40000, "years_of_service": 4.4,
        "covered": True, "waiver": False}))
    check("d: 4.4 stays 4, not eligible",
          r["completed_years"] == 4 and r["eligible"] is False)
    # (e) death/disablement waiver at 2 years -> eligible
    r = gratuity_engine.build(gratuity_engine.parse_inputs({
        "last_drawn_salary": 30000, "years_of_service": 2,
        "covered": True, "waiver": True}))
    check("e: waiver eligible", r["eligible"] is True)
    check("e: formula 34615.38",
          abs(r["formula_amount"] - 34615.38) < 0.01,
          str(r["formula_amount"]))
    # (f) cap: Rs 2,00,000 salary, 20 years -> 2,00,000*15*20/26 = 23,07,692.31 -> capped 20,00,000
    r = gratuity_engine.build(gratuity_engine.parse_inputs({
        "last_drawn_salary": 200000, "years_of_service": 20,
        "covered": True, "waiver": False}))
    check("f: capped flag", r["capped_at_20_lakh"] is True)
    check("f: gratuity 2000000", r["gratuity"] == 2000000.0,
          str(r["gratuity"]))
    check("f: raw above cap", r["formula_amount"] > 2000000)
    # (g) not covered by Act -> divisor 30: 50000*15*7/30 = 175,000
    r = gratuity_engine.build(gratuity_engine.parse_inputs({
        "last_drawn_salary": 50000, "years_of_service": 7,
        "covered": False, "waiver": False}))
    check("g: divisor 30", r["divisor"] == 30)
    check("g: formula 175000", abs(r["formula_amount"] - 175000) < 0.01,
          str(r["formula_amount"]))
    # validation
    for bad, why in [
            ({"last_drawn_salary": 0, "years_of_service": 7}, "salary 0"),
            ({"last_drawn_salary": -100, "years_of_service": 7}, "salary -ve"),
            ({"last_drawn_salary": 50000, "years_of_service": -1}, "years -ve"),
            ({"last_drawn_salary": 50000, "years_of_service": 61}, "years 61"),
            ({"last_drawn_salary": 50000}, "missing years"),
            ("not a dict", "non-dict payload"),
    ]:
        try:
            gratuity_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    # export renders
    r = gratuity_engine.build(gratuity_engine.parse_inputs({
        "last_drawn_salary": 50000, "years_of_service": 7,
        "covered": True, "waiver": False}))
    md = gratuity_engine.export_text(r, "md")
    check("export md has 201,923.08", "201,923.08" in md, md[:300])
    txt = gratuity_engine.export_text(r, "txt")
    check("export txt has formula", "15 x 7 / 26" in txt)
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
