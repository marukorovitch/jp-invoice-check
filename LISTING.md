# MCPize Store Listing Copy — JP Invoice Check

Paste-ready copy for the MCPize marketplace listing (dashboard fields or
`mcpize publish`). Prepared 2026-12-06.

## Title

JP Invoice Check

## Tagline (short description)

Japanese invoice compliance for AI assistants — Corporate Number & T-number
validation, Qualified Invoice System tax calculation, bank-account and
fiscal-period checks. Offline, deterministic, no API key.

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

JP Invoice Check gives your AI assistant six tools that implement these
rules exactly, plus the surrounding format checks:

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

**Who it's for:** freelancers and SaaS products invoicing Japanese clients,
accounting tools adding Japan support, and Japanese SMBs that want these
checks inside their AI workflow.

**Honest limits:** validation is format / check-digit only. Whether a
Corporate Number is currently assigned, or a T-number registration is
active vs. cancelled, must be confirmed on the NTA publication sites.
Bank-account existence and holder-name matching cannot be verified by
format checks — the tools say so in their own output.

**No API key, no external calls.** Every check runs deterministically
offline.

### Example prompts

- "Is T1180301018771 a well-formed invoice registration number?"
- "Calculate the tax on this invoice: ¥10,000 consulting at 10% and a
  ¥1,080 bento at the reduced 8% rate."
- "Split ¥11,000 tax-inclusive at 10% into net and tax."
- "Our client's closing month is March — which fiscal period is
  2026-12-05 in, and what quarter is that?"

## Pricing

- **Free:** 20 calls/day — enough to evaluate every tool.
- **Pro: $9/month** — full use for production invoicing workflows.

CLI form: `mcpize publish --pricing "Free 20 req/day, Pro $9/mo"`

(Pricing is set in the MCPize dashboard or via the CLI command above —
it does not live in mcpize.yaml. MCPize's minimum subscription price is
$5/mo; $9/mo matches the neighbouring Japan Business Data server.)

## Category & tags (suggested)

- Category: Developer tools / Finance & accounting (pick the most specific
  available at publish time)
- Tags: japan, invoice, tax, consumption-tax, corporate-number, compliance

## Assets

- Icon: **done** — `icon-512.png` in this package (512×512 PNG, invoice
  page + ¥ mark, navy/teal)
- Optional: a short screenshot/demo of a tool call in Claude or Cursor
  (can only be captured after the server is deployed)
