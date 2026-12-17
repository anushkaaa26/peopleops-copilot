"""Tests for Indian & Global PII Redactor."""
from __future__ import annotations

from app.core.pii_redactor import redact_pii


def test_redacts_pan_aadhaar_phone_email_ctc_bank():
    sample = (
        "My PAN is ABCDE1234F, Aadhaar is 2345 6789 1234, phone +91-9811456723, "
        "email rohan.sharma@gmail.com, current CTC 28.5 LPA, account number 12345678901234, "
        "and IFSC HDFC0001234."
    )
    res = redact_pii(sample)
    assert res.pii_redacted_count >= 7
    for token in ["[IN_PAN]", "[IN_AADHAAR]", "[PHONE]", "[EMAIL]", "[SALARY_CTC]", "[BANK_ACCOUNT]", "[IFSC_CODE]"]:
        assert token in res.redacted_text
    assert "ABCDE1234F" not in res.redacted_text
    assert "2345 6789 1234" not in res.redacted_text
    assert "9811456723" not in res.redacted_text
    assert "rohan.sharma@gmail.com" not in res.redacted_text
    assert "28.5 LPA" not in res.redacted_text
    assert "12345678901234" not in res.redacted_text


def test_does_not_overredact_normal_policy_question():
    q = "How many days of Casual Leave and Earned Leave do Gurugram employees get?"
    res = redact_pii(q)
    assert res.pii_redacted_count == 0
    assert res.redacted_text == q
