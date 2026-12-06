"""Pure, deterministic logic for JP Invoice Check MCP server.

Implements publicly specified Japanese rules:
- Corporate Number (法人番号) check digit, National Tax Agency algorithm.
- Qualified Invoice Issuer registration number (T-number): 'T' + Corporate Number.
- Consumption tax calculation under the Qualified Invoice System (インボイス制度):
  tax is calculated once per tax-rate group on the summed base, with one
  rounding (floor / ceil / round-half-up) per group.
- Japanese bank-transfer (Zengin) account format checks: format only,
  this module cannot and does not verify that an account exists.
- Fiscal period calculation for a Japanese company with a given closing month.
"""
from __future__ import annotations

import calendar as _cal
import math
from datetime import date

VALID_RATES = (10, 8)


def _digits_only(s: str) -> str:
    return "".join(ch for ch in str(s) if ch.isdigit())


def corporate_number_check_digit(base12: str) -> int:
    """base12: the 12 base digits ( Corporate Number without its leading check digit)."""
    rev = base12[::-1]
    total = sum(int(rev[i]) * (1 if (i + 1) % 2 == 1 else 2) for i in range(12))
    return 9 - (total % 9)


def validate_corporate_number(number: str) -> dict:
    raw = str(number).strip()
    digits = _digits_only(raw)
    result = {"input": raw, "normalized": digits, "valid": False, "errors": []}
    if len(digits) != 13:
        result["errors"].append(f"Corporate Number must be 13 digits, got {len(digits)}.")
        return result
    expected = corporate_number_check_digit(digits[1:])
    result["check_digit_expected"] = expected
    result["check_digit_actual"] = int(digits[0])
    if expected != int(digits[0]):
        result["errors"].append("Check digit mismatch: this number cannot be a valid Corporate Number.")
        return result
    result["valid"] = True
    result["note"] = ("Format and check digit are valid. This does NOT prove the number is "
                      "currently assigned; check the NTA Corporate Number Publication Site for assignment status.")
    return result


def validate_invoice_registration_number(number: str) -> dict:
    raw = str(number).strip().upper()
    result = {"input": raw, "valid": False, "errors": []}
    if not raw.startswith("T"):
        result["errors"].append("A Qualified Invoice Issuer registration number starts with 'T'.")
        return result
    digits = raw[1:]
    if len(digits) != 13 or not digits.isdigit():
        result["errors"].append("After 'T' there must be exactly 13 digits (the issuer's Corporate Number).")
        return result
    inner = validate_corporate_number(digits)
    result["corporate_number"] = digits
    result["check_digit_valid"] = inner["valid"]
    if not inner["valid"]:
        result["errors"].append("The embedded Corporate Number fails its check digit, so this T-number is malformed.")
        return result
    result["valid"] = True
    result["note"] = ("Format and check digit are valid. Registration status (active / cancelled) must be "
                      "confirmed on the NTA Qualified Invoice Issuer Publication Site.")
    return result


def _round_yen(x: float, mode: str) -> int:
    if mode == "floor":
        return math.floor(x)
    if mode == "ceil":
        return math.ceil(x)
    if mode == "round":  # round half up, the Japanese 四捨五入 convention
        return math.floor(x + 0.5)
    raise ValueError("rounding must be 'floor', 'ceil' or 'round'")


def calculate_invoice_tax(lines: list[dict], amounts_include_tax: bool = False,
                           rounding: str = "floor") -> dict:
    """lines: [{description, amount (yen, integer, line total), tax_rate (10 or 8)}]

    Qualified-invoice rule applied: consumption tax is computed once per
    tax-rate group over the summed base of that group, rounded once.
    """
    if rounding not in ("floor", "ceil", "round"):
        raise ValueError("rounding must be 'floor', 'ceil' or 'round'")
    groups: dict[int, int] = {}
    for ln in lines:
        rate = int(ln["tax_rate"])
        if rate not in VALID_RATES:
            raise ValueError(f"tax_rate must be 10 or 8, got {rate}")
        amt = int(ln["amount"])
        groups[rate] = groups.get(rate, 0) + amt
    breakdown = []
    grand_base = grand_tax = grand_total = 0
    for rate in sorted(groups, reverse=True):
        summed = groups[rate]
        if amounts_include_tax:
            total = summed
            tax = _round_yen(total * rate / (100 + rate), rounding)
            base = total - tax
        else:
            base = summed
            tax = _round_yen(base * rate / 100, rounding)
            total = base + tax
        breakdown.append({"tax_rate_percent": rate, "taxable_base_yen": base,
                          "consumption_tax_yen": tax, "total_incl_tax_yen": total})
        grand_base += base
        grand_tax += tax
        grand_total += total
    return {"amounts_include_tax": amounts_include_tax, "rounding": rounding,
            "by_rate": breakdown, "subtotal_excl_tax_yen": grand_base,
            "total_consumption_tax_yen": grand_tax, "grand_total_incl_tax_yen": grand_total,
            "rule": "Tax computed once per rate group on the summed base, rounded once per group (Qualified Invoice System)."}


def split_tax_inclusive(amount: int, tax_rate: int, rounding: str = "floor") -> dict:
    if int(tax_rate) not in VALID_RATES:
        raise ValueError("tax_rate must be 10 or 8")
    tax = _round_yen(int(amount) * int(tax_rate) / (100 + int(tax_rate)), rounding)
    return {"total_incl_tax_yen": int(amount), "tax_rate_percent": int(tax_rate),
            "consumption_tax_yen": tax, "amount_excl_tax_yen": int(amount) - tax,
            "rounding": rounding}


def validate_bank_account(bank_code: str, branch_code: str, account_number: str,
                          account_type: str = "ordinary") -> dict:
    errors, warnings = [], []
    bc, br, an = _digits_only(bank_code), _digits_only(branch_code), _digits_only(account_number)
    if len(bc) != 4:
        errors.append(f"Bank code (金融機関コード) must be 4 digits, got {len(bc)}.")
    if len(br) != 3:
        errors.append(f"Branch code (支店コード) must be 3 digits, got {len(br)}.")
    if len(an) > 7:
        errors.append(f"Account number must be at most 7 digits, got {len(an)}.")
    elif len(an) < 7:
        warnings.append("Account number was shorter than 7 digits; Zengin format zero-pads it on the left.")
    if account_type not in ("ordinary", "checking"):
        errors.append("account_type must be 'ordinary' (普通) or 'checking' (当座).")
    return {"valid": not errors, "errors": errors, "warnings": warnings,
            "normalized": {"bank_code": bc.zfill(4), "branch_code": br.zfill(3),
                           "account_number": an.zfill(7),
                           "account_type": "普通預金" if account_type == "ordinary" else "当座預金"},
            "note": "Format check only. Existence of the account and name matching (口座名義) cannot be verified here."}


def fiscal_period(closing_month: int, on_date: str) -> dict:
    if not 1 <= int(closing_month) <= 12:
        raise ValueError("closing_month must be 1-12")
    d = date.fromisoformat(on_date)
    cm = int(closing_month)
    # Period end = last day of closing_month; find the period containing d.
    end_year = d.year if (d.month, d.day) <= (cm, _cal.monthrange(d.year, cm)[1]) else d.year + 1
    if d.month > cm or (d.month == cm and d.day > _cal.monthrange(d.year, cm)[1]):
        end_year = d.year + 1
    elif d.month <= cm:
        end_year = d.year
    # Simpler robust computation:
    end_candidate = date(end_year, cm, _cal.monthrange(end_year, cm)[1])
    if d > end_candidate:
        end_year += 1
        end_candidate = date(end_year, cm, _cal.monthrange(end_year, cm)[1])
    end = end_candidate
    # Start = day after previous period end (one year earlier)
    prev_end_year = end_year - 1
    prev_end = date(prev_end_year, cm, _cal.monthrange(prev_end_year, cm)[1])
    start = date.fromordinal(prev_end.toordinal() + 1)
    month_index = (d.year - start.year) * 12 + (d.month - start.month) + 1
    quarter = (month_index - 1) // 3 + 1
    return {"closing_month": cm, "fiscal_year_label": f"{start.year}年度",
            "period_start": start.isoformat(), "period_end": end.isoformat(),
            "date": d.isoformat(), "month_of_period": month_index, "quarter": quarter,
            "note": "Fiscal-year label uses the year in which the period starts (the standard Japanese convention for April-start years, applied uniformly)."}
