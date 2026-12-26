import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset

from copilot.config import ROOT
from copilot.drift import degrade, features, vocabulary_from
from copilot.train import REFERENCE_PATH, load_model

REPORT_PATH = ROOT / "reports" / "drift_report.html"


def main() -> None:
    reference = pd.read_csv(REFERENCE_PATH)
    model = load_model()
    vocabulary = vocabulary_from(reference["text"])
    current_text = degrade(reference["text"])
    reference_features = features(reference["text"], model, vocabulary)
    current_features = features(current_text, model, vocabulary)
    snapshot = Report([DataDriftPreset()]).run(current_features, reference_features)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    snapshot.save_html(str(REPORT_PATH))
    print(REPORT_PATH)


if __name__ == "__main__":
    main()
