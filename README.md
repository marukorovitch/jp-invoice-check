# JP Invoice Check — MCP Server

**Japanese invoice & company compliance checks for AI assistants.**
For freelancers, SaaS products and accounting tools that invoice into Japan —
and for Japanese SMBs that need the same checks inside their AI workflow.

Japan's Qualified Invoice System (インボイス制度, since Oct 2023) made two
things painful for software: (1) a buyer's registration number (T-number) must
be a real Corporate Number with a valid check digit, and (2) consumption tax
must be calculated **once per tax-rate group**, rounded once — not per line.
This server does both, plus the surrounding format checks, deterministically
and offline. No API keys, no external calls.

## Tools (6)

| Tool | What it does |
|---|---|
| `validate_corporate_number` | 13-digit Corporate Number (法人番号): format + official NTA check digit |
| `validate_invoice_registration_number` | T-number (T + Corporate Number): format + embedded check digit |
| `calculate_invoice_tax` | Invoice consumption tax per Qualified Invoice System rules: per-rate grouping (10% / 8% reduced), one rounding per group, floor / ceil / round, tax-exclusive or tax-inclusive inputs |
| `split_tax_inclusive` | Split a tax-inclusive yen amount into net + embedded tax |
| `validate_bank_account` | Zengin format check: 4-digit bank code, 3-digit branch code, ≤7-digit account number, 普通/当座 |
| `fiscal_period` | Fiscal period for a company with a given closing month: start/end dates, 年度 label, month of period, quarter |

Honest limits, stated in the tool outputs themselves: validation is
format/check-digit only. Whether a Corporate Number is currently assigned, or
a T-number registration is active vs. cancelled, must be confirmed on the NTA
publication sites. Bank-account existence / holder-name matching cannot be
verified by format checks.

## Why this server (catalogue gap)

Checked against MCPize's public catalogue (2026-12-05): existing Japan
servers cover addresses/postal codes/business days (Japan Business Data,
$9/mo), kanji numerals & yen formatting (Japan Number MCP, free), holidays &
era names (two free calendar servers), and Japanese stock data (JPStock).
**None covers Corporate Numbers, T-numbers, or invoice-system tax
calculation.** This server is complementary to all of them, not a clone.

## Run locally

```bash
pip install -r requirements.txt   # mcp>=1.2,<2 (v1 SDK / FastMCP)
python server.py                  # stdio transport
```

Test (scripted MCP client over stdio; launches the server, lists tools,
calls all 6 tools — 12 calls including invalid-input cases):

```bash
python test_client.py
```

Verified 2026-12-05: all 12 calls returned, no errors, arithmetic checked
(e.g. mixed 10%/8% invoice ¥10,999@10% + ¥1,080@8% → tax ¥1,099 + ¥86,
grand total ¥13,264; ¥1,100 incl. @10% → tax ¥100).

## Pricing suggestion (MCPize)

- **Free:** 20 calls/day — enough to evaluate, mirrors MCPize's own
  developer-tool free-tier guidance.
- **Pro: $9/mo** — full use. Matches the proven $9/mo price point of the
  neighbouring Japan Business Data server.

Revenue math (creator keeps 80% on MCPize; payouts monthly via Stripe
Connect once balance ≥ $50):
$9 × 80% = **$7.20 per subscriber/month**. ¥1,000/day ≈ ¥30,000/month
≈ $200/month at ¥150/$ → **≈ 28 Pro subscribers**. That is the long-term
target for this track, not a day-1 expectation.

## Listing on MCPize — remaining steps

Verified against MCPize's public docs 2026-12-06 (publish guide, FAQ,
monetization guide). Full detail: `../mcpize-publish-runbook.md`.
Store-ready copy: `LISTING.md`. Deploy config: `mcpize.yaml` (done).

1. Create a developer account on MCPize and verify email
   (`mcpize login` from this directory also works; CLI is
   `npm install -g mcpize`).
2. Deploy: `mcpize deploy` in this directory. MCPize hosts the server
   (STDIO is auto-bridged to HTTP), and a server deployed on MCPize
   hosting is **approved automatically** once the deploy succeeds.
   A public GitHub repository is an *alternative* deploy route
   (connect repo → auto-deploy on push), **not** a requirement.
3. Set pricing in the dashboard or CLI:
   `mcpize publish --pricing "Free 20 req/day, Pro $9/mo"`.
   Pricing does not live in mcpize.yaml.
4. **Connect Stripe Connect in the dashboard Payouts section — this step
   needs the user personally** (Stripe identity verification / KYC and
   bank account details). Per MCPize's own guide this comes *after*
   publishing: it gates **payouts only, not publication**. Payouts are
   automatic once the balance reaches $50.
5. After listing: watch listing visitors → connects → tool calls →
   free-to-Pro upgrades, per MCPize's own guidance.

No account has been created and nothing has been deployed yet.
