import mlflow
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from copilot.config import ROOT
from copilot.data import load_tickets
from copilot.train import build_pipeline, save_artifacts, train


def _logistic() -> Pipeline:
    return Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2)),
            ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
        ]
    )


def _score(model: Pipeline, test_text, test_label) -> dict[str, float]:
    predicted = model.predict(test_text)
    return {
        "accuracy": float(accuracy_score(test_label, predicted)),
        "f1_macro": float(f1_score(test_label, predicted, average="macro")),
    }


def main() -> None:
    tickets = load_tickets()
    train_df, test_df = train_test_split(
        tickets, test_size=0.2, random_state=42, stratify=tickets["label"]
    )
    mlflow.set_tracking_uri(f"sqlite:///{ROOT / 'mlflow.db'}")
    mlflow.set_experiment("triage")

    candidates = {
        "linear_svc": build_pipeline(),
        "logistic_regression": _logistic(),
    }
    scored = {}
    for name, model in candidates.items():
        model.fit(train_df["text"], train_df["label"])
        metrics = _score(model, test_df["text"], test_df["label"])
        scored[name] = (model, metrics)
        with mlflow.start_run(run_name=name):
            mlflow.log_param("model", name)
            mlflow.log_param("rows", len(tickets))
            mlflow.log_metrics(metrics)
            mlflow.sklearn.log_model(model, name="model")
        print(name, metrics)

    best_name = max(scored, key=lambda name: scored[name][1]["f1_macro"])
    best_model, best_metrics = scored[best_name]
    if best_metrics["f1_macro"] < 0.70:
        raise SystemExit(f"f1_macro {best_metrics['f1_macro']:.3f} is below 0.70")

    # Refit the winner on the same split helper so the saved model matches train().
    model, metrics = train(tickets)
    if best_name != "linear_svc":
        model = best_model
        metrics = best_metrics
    save_artifacts(model, train_df.sample(n=min(800, len(train_df)), random_state=42))
    print("saved", best_name, metrics)


if __name__ == "__main__":
    main()
