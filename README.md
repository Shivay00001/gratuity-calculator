# Gratuity Calculator

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Gratuity under the Payment of Gratuity Act, 1972: last drawn salary (Basic + DA) x 15 x completed years / 26, with the 5-year eligibility rule, the Rs 20 lakh cap and the s.10(10) tax-exemption figure. **Estimate only — not legal or tax advice.**

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules (verified 11 Nov 2026)

- Formula (Act-covered employees): **Gratuity = last drawn salary (Basic + DA only, NOT gross/CTC) x 15 x completed years of service / 26** — 15 days' wages per completed year; 26 = assumed working days in a month.
- Eligibility: **5 years' continuous service** with the same employer. A part-year of **6 months or more rounds up** to a full year (4 years + 240 days in the 5th year counts as 5). The 5-year rule is **waived on death or permanent disablement**.
- Statutory cap: **Rs 20,00,000** (2018 amendment; lifetime limit, not per employer).
- Tax (private-sector, Act-covered): exempt amount is the least of (a) actual gratuity received, (b) Rs 20 lakh, (c) the formula amount; anything above is taxable as salary (Income-tax Act s.10(10)(ii)). Government employees: fully exempt.
- Employers **not** covered by the Act (under 10 employees): divisor **30** instead of 26, and the exemption uses the average salary of the last 10 months (s.10(10)(iii)).
- Under the Code on Social Security 2020 (rules notified effective 21 Nov 2025), fixed-term contract employees become eligible for pro-rata gratuity after 1 year — noted here, not implemented, as the Act formula remains the default.

Sources (11 Nov 2026 search): hrstoolbox.com, businesstoday.in, peoplevio.in, cadialogue.in, tankhapay.com — all agreeing on the formula, 5-year rule, Rs 20 lakh cap and divisor 30 for non-covered employers.