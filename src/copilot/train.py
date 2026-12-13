from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from copilot.config import ROOT

MODEL_PATH = ROOT / "models" / "triage.joblib"
REFERENCE_PATH = ROOT / "models" / "reference.csv"


def build_pipeline() -> Pipeline:
    return Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2)),
            ("clf", LinearSVC(class_weight="balanced")),
        ]
    )


def train(df: pd.DataFrame, seed: int = 42) -> tuple[Pipeline, dict[str, float]]:
    train_df, test_df = train_test_split(
        df, test_size=0.2, random_state=seed, stratify=df["label"]
    )
    model = build_pipeline()
    model.fit(train_df["text"], train_df["label"])
    predicted = model.predict(test_df["text"])
    metrics = {
        "accuracy": float(accuracy_score(test_df["label"], predicted)),
        "f1_macro": float(f1_score(test_df["label"], predicted, average="macro")),
    }
    return model, metrics


def save_artifacts(model: Pipeline, reference: pd.DataFrame) -> None:
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    reference[["text", "label"]].to_csv(REFERENCE_PATH, index=False)


def load_model(path: Path = MODEL_PATH) -> Pipeline:
    # Artefato gerado pelo treino local deste repositório, não enviado pelo usuário.
    return joblib.load(path)
