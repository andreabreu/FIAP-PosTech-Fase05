import pandas as pd

from copilot.data import prepare


def test_prepare_filtra_idioma_mapeia_filas_e_remove_duplicatas():
    raw = pd.DataFrame(
        {
            "subject": ["VPN", "VPN", None, "Rechnung", "Film"],
            "body": ["down", "down", "refund me", "falsch", "x"],
            "queue": [
                "IT Support",
                "IT Support",
                "Billing and Payments",
                "Billing and Payments",
                "Games",
            ],
            "language": ["en", "en", "en", "de", "en"],
        }
    )
    out = prepare(raw)
    assert out.to_dict("records") == [
        {"text": "VPN down", "label": "technical"},
        {"text": "refund me", "label": "billing"},
    ]
