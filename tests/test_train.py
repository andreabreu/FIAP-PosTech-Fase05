import pandas as pd

from copilot.train import train


def test_train_separates_three_classes():
    rows = []
    samples = {
        "technical": "vpn router wifi outage",
        "billing": "invoice refund payment card",
        "general": "hello account question hours",
    }
    for label, text in samples.items():
        for index in range(20):
            rows.append({"text": f"{text} case {index}", "label": label})
    model, metrics = train(pd.DataFrame(rows))
    assert set(metrics) == {"accuracy", "f1_macro"}
    assert metrics["f1_macro"] > 0.9
    assert model.predict(["vpn down"])[0] == "technical"
