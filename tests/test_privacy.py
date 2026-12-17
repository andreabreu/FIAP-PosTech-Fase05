import pytest

from copilot.privacy import mask_pii


@pytest.mark.parametrize(
    "raw, masked",
    [
        ("mail me at ana@acme.com", "mail me at [EMAIL]"),
        ("CPF 123.456.789-09", "CPF [CPF]"),
        ("CPF 12345678909", "CPF [CPF]"),
        ("call +55 11 98170-0028", "call [PHONE]"),
        ("card 4111 1111 1111 1111", "card [CARD]"),
        ("router at 192.168.0.1", "router at [IP]"),
        ("error 404 on port 8080", "error 404 on port 8080"),
    ],
)
def test_mask_pii(raw, masked):
    assert mask_pii(raw) == masked
