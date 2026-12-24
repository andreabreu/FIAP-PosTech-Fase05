import pandas as pd

from copilot.drift import degrade, features, vocabulary_from
from copilot.train import train


def test_degrade_is_deterministic_and_raises_oov():
    texts = pd.Series(
        [
            "vpn router is down and the wifi led is red",
            "please reset the admin password on the router",
            "internet outage after the firmware update",
        ]
        * 8
    )
    first = degrade(texts, seed=42)
    second = degrade(texts, seed=42)
    assert first.tolist() == second.tolist()
    assert len(first) == len(texts)

    frame = pd.DataFrame(
        {
            "text": texts.tolist() + ["invoice refund payment"] * 8 + ["hello account question"] * 8,
            "label": ["technical"] * len(texts) + ["billing"] * 8 + ["general"] * 8,
        }
    )
    model, _ = train(frame)
    vocabulary = vocabulary_from(texts)
    before = features(texts, model, vocabulary)["oov_ratio"].mean()
    after = features(first, model, vocabulary)["oov_ratio"].mean()
    assert after - before > 0.3


def test_report_is_written(tmp_path):
    from evidently import Report
    from evidently.presets import DataDriftPreset

    reference = pd.DataFrame(
        {"chars": [10, 12, 11, 13], "words": [2, 3, 2, 3], "oov_ratio": [0.0, 0.1, 0.0, 0.1], "category": ["technical"] * 4}
    )
    current = pd.DataFrame(
        {"chars": [40, 42, 41, 43], "words": [8, 9, 8, 9], "oov_ratio": [0.9, 0.8, 0.9, 0.85], "category": ["billing"] * 4}
    )
    path = tmp_path / "drift.html"
    Report([DataDriftPreset()]).run(current, reference).save_html(str(path))
    html = path.read_text(encoding="utf-8")
    assert "Drift" in html
