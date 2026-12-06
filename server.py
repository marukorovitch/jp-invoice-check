"""JP Invoice Check — MCP server.

Tools for anyone invoicing into Japan or building Japan accounting features:
Corporate Number / T-number validation, Qualified Invoice System consumption
tax calculation, tax-inclusive splitting, Zengin bank-account format checks,
and Japanese fiscal-period calculation. Deterministic, offline, no API keys.

Run (stdio):  python server.py
"""
from mcp.server.fastmcp import FastMCP

import jp_invoice as jp

mcp = FastMCP("jp-invoice-check")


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


def main():
    mcp.run()


if __name__ == "__main__":
    main()
