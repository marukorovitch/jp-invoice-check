# MCPize Store Listing Copy — JP Business Data

Paste-ready copy for the MCPize marketplace listing (dashboard fields or
`mcpize publish`). Prepared 2026-12-06 (bundle of JP Invoice Check +
JP Business Days; the hosted slug stays `jp-invoice-check`, only the
display name changes).

## Title

JP Business Data

## Tagline (short description)

Japanese business data for AI assistants — Corporate Number & T-number
validation, Qualified Invoice System tax calculation, bank-account and
fiscal-period checks, plus business-day and national-holiday tools.
Offline, deterministic, no API key.

## Long description

Invoicing into Japan means two rules that generic tools get wrong:

1. **Registration numbers are checkable.** A buyer's T-number (Qualified
   Invoice Issuer registration number) is a Corporate Number (法人番号) with
   an official check digit. A malformed number is detectable instantly —
   before it lands on an invoice.
2. **Consumption tax is not per-line.** Under Japan's Qualified Invoice
   System (インボイス制度), tax is calculated **once per tax-rate group**
   (10% standard / 8% reduced) on the summed base, and rounded **once** per
   group. Per-line rounding produces invoices that don't reconcile.

JP Business Data gives your AI assistant six invoice & tax tools that
implement these rules exactly, plus the surrounding format checks:

- `validate_corporate_number` — 13-digit Corporate Number: format + official
  NTA check digit
- `validate_invoice_registration_number` — T-number: format + embedded
  check digit
- `calculate_invoice_tax` — invoice consumption tax per Qualified Invoice
  System rules: per-rate grouping, one rounding per group (floor / ceil /
  round), tax-exclusive or tax-inclusive inputs
- `split_tax_inclusive` — split a tax-inclusive yen amount into net + tax
- `validate_bank_account` — Zengin format check: bank code, branch code,
  account number, 普通 / 当座
- `fiscal_period` — fiscal period, 年度 label, month and quarter for any
  closing month

And scheduling anything with Japan goes wrong in predictable ways:
weekends are not the whole story, because Japan's national holidays —
and the substitute holidays (振替休日) and citizens' holidays (国民の休日)
they generate around Golden Week and Silver Week — are rule-based, not
listed anywhere simple. The bundle's six business-day tools implement the
full Japanese holiday rules and the arithmetic built on top of them:

- `is_business_day` — is a date a business day in Japan? Returns the
  weekday and the holiday's English and Japanese names when it is one
- `list_holidays` — every national holiday for a year (2022-2099), with
  substitute and citizens' holidays included
- `business_days_between` — business-day count for a range, with total /
  weekend / weekday-holiday breakdown and the holidays inside the range
- `add_business_days` — move forward or backward N business days
  (e.g. "payment is due in 5 business days, Japan calendar")
- `next_business_day` — the first business day strictly after a date
- `previous_business_day` — the first business day strictly before a date

**Who it's for:** freelancers and SaaS products invoicing Japanese clients,
accounting and scheduling tools adding Japan support, overseas teams
coordinating with Japanese clients, and Japanese SMBs that want these
checks inside their AI workflow.

**Honest limits:** validation is format / check-digit only. Whether a
Corporate Number is currently assigned, or a T-number registration is
active vs. cancelled, must be confirmed on the NTA publication sites.
Bank-account existence and holder-name matching cannot be verified by
format checks — the tools say so in their own output. Holiday rules are
the current Japanese holiday law, applied uniformly over 2022-2099; the
one-off Olympic-year shifts of 2020/2021 are not modelled, and
company-specific closures (New Year company holidays, Obon) are customs,
not national holidays.

**No API key, no external calls.** Every check runs deterministically
offline.

### Example prompts

- "Is T1180301018771 a well-formed invoice registration number?"
- "Calculate the tax on this invoice: ¥10,000 consulting at 10% and a
  ¥1,080 bento at the reduced 8% rate."
- "Split ¥11,000 tax-inclusive at 10% into net and tax."
- "Our client's closing month is March — which fiscal period is
  2026-12-05 in, and what quarter is that?"
- "Is 2026-09-22 a business day in Japan?"
- "List Japan's national holidays in 2027."
- "How many business days are there between April 27 and May 8, 2026?"
- "If an invoice is issued on 2026-05-01 and due in 1 business day
  (Japan), what date is it due?"

## Pricing

- **Free:** 20 calls/day (set in the dashboard as 600 calls/month — the
  dashboard free-tier UI is monthly-only) — enough to evaluate every tool.
- **Pro: $9/month** — full use of all 12 tools for production workflows.

CLI form: `mcpize publish --pricing "Free 20 req/day, Pro $9/mo"`

(Pricing is set in the MCPize dashboard or via the CLI command above —
it does not live in mcpize.yaml. MCPize's minimum subscription price is
$5/mo; $9/mo matches the neighbouring Japan Business Data server.)

## Category & tags (suggested)

- Category: Developer tools / Finance & accounting (pick the most specific
  available at publish time)
- Tags: japan, invoice, tax, consumption-tax, corporate-number, compliance,
  business-days, holidays, calendar, scheduling

(10 tags listed. If the store enforces a lower tag limit at publish time,
drop from the end of the list — scheduling, calendar, holidays first.)

## Assets

- Icon: **done** — `icon-512.png` in this package (512×512 PNG, invoice
  page + ¥ mark, navy/teal) — kept from JP Invoice Check for the bundle
- Optional: a short screenshot/demo of a tool call in Claude or Cursor
  (can only be captured after the server is deployed)
