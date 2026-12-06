"""JP Business Data — MCP server (bundle).

Two tool groups for anyone doing business with Japan:

- Invoice & company compliance: Corporate Number / T-number validation,
  Qualified Invoice System consumption tax calculation, tax-inclusive
  splitting, Zengin bank-account format checks, and Japanese fiscal-period
  calculation.
- Business days & holidays: business-day checks against Japanese weekends
  and national holidays (祝日), including substitute holidays (振替休日)
  and citizens' holidays (国民の休日), full holiday lists per year,
  business-day counting and business-day arithmetic.

Deterministic, offline, no API keys.

Run (stdio):  python server.py
"""
from mcp.server.fastmcp import FastMCP

import jp_invoice as jp
import jp_business_days as jb

mcp = FastMCP("jp-business-data")


# --- Invoice & company compliance (jp_invoice) ---

@mcp.tool()
def validate_corporate_number(number: str) -> dict:
    """Validate a Japanese Corporate Number (法人番号, 13 digits) by format and
    its official NTA check digit. Accepts hyphens/spaces. Does not prove the
    number is currently assigned."""
    return jp.validate_corporate_number(number)


@mcp.tool()
def validate_invoice_registration_number(number: str) -> dict:
    """Validate a Japanese Qualified Invoice Issuer registration number
    (T-number, e.g. T1180301018771): 'T' followed by a 13-digit Corporate
    Number whose check digit must verify. Does not check active/cancelled
    registration status."""
    return jp.validate_invoice_registration_number(number)


@mcp.tool()
def calculate_invoice_tax(lines: list[dict], amounts_include_tax: bool = False,
                          rounding: str = "floor") -> dict:
    """Calculate Japanese consumption tax for an invoice under the Qualified
    Invoice System. Each line: {"description": str, "amount": int yen (line
    total), "tax_rate": 10 or 8}. Tax is computed once per rate group on the
    summed base and rounded once per group. rounding: 'floor' (default),
    'ceil' or 'round'. Set amounts_include_tax=true when line amounts already
    include tax."""
    return jp.calculate_invoice_tax(lines, amounts_include_tax, rounding)


@mcp.tool()
def split_tax_inclusive(amount: int, tax_rate: int, rounding: str = "floor") -> dict:
    """Split a tax-inclusive yen amount into its net amount and the embedded
    Japanese consumption tax portion. tax_rate is 10 or 8."""
    return jp.split_tax_inclusive(amount, tax_rate, rounding)


@mcp.tool()
def validate_bank_account(bank_code: str, branch_code: str, account_number: str,
                          account_type: str = "ordinary") -> dict:
    """Format-check Japanese bank-transfer (Zengin) details: 4-digit bank
    code, 3-digit branch code, account number up to 7 digits (zero-padded),
    account_type 'ordinary' (普通) or 'checking' (当座). Format only — account
    existence and holder-name matching cannot be verified."""
    return jp.validate_bank_account(bank_code, branch_code, account_number, account_type)


@mcp.tool()
def fiscal_period(closing_month: int, on_date: str) -> dict:
    """For a Japanese company with the given closing month (決算月, 1-12),
    return the fiscal period containing on_date (YYYY-MM-DD): period start
    and end, fiscal-year label (年度), month of the period and quarter."""
    return jp.fiscal_period(closing_month, on_date)


# --- Business days & holidays (jp_business_days) ---

@mcp.tool()
def is_business_day(date: str) -> dict:
    """Check whether a date (YYYY-MM-DD) is a business day in Japan:
    not a Saturday/Sunday and not a national holiday (祝日), substitute
    holiday (振替休日), or citizens' holiday (国民の休日). Returns the
    weekday and, when applicable, the holiday's English and Japanese names."""
    return jb.is_business_day(date)


@mcp.tool()
def list_holidays(year: int) -> dict:
    """List all Japanese national holidays for a year (2022-2099), with
    dates, weekday, and English + Japanese names, including substitute
    holidays (振替休日) and citizens' holidays (国民の休日)."""
    return jb.list_holidays(year)


@mcp.tool()
def business_days_between(start: str, end: str) -> dict:
    """Count business days between two dates (YYYY-MM-DD, inclusive of both
    ends) under the Japanese calendar. Returns total days, business days,
    weekend days, weekday holidays, and the holidays inside the range."""
    return jb.business_days_between(start, end)


@mcp.tool()
def add_business_days(date: str, n: int) -> dict:
    """Move forward (n > 0) or backward (n < 0) by n Japanese business days
    from a date (YYYY-MM-DD). The starting date itself is not counted, so
    add_business_days(d, 1) is the next business day even when d is one."""
    return jb.add_business_days(date, n)


@mcp.tool()
def next_business_day(date: str) -> dict:
    """Return the first Japanese business day strictly after the given date
    (YYYY-MM-DD), skipping weekends and Japanese holidays."""
    return jb.next_business_day(date)


@mcp.tool()
def previous_business_day(date: str) -> dict:
    """Return the first Japanese business day strictly before the given date
    (YYYY-MM-DD), skipping weekends and Japanese holidays."""
    return jb.previous_business_day(date)


def main():
    mcp.run()


if __name__ == "__main__":
    main()
