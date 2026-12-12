from pathlib import Path

import pandas as pd
from huggingface_hub import hf_hub_download

from copilot.config import ROOT

DATASET_REPO = "Tobi-Bueck/customer-support-tickets"
DATASET_REVISION = "ddf1c81a5475992c4fa6752bf1e8b4e31f07bbeb"
DATASET_FILE = "aa_dataset-tickets-multi-lang-5-2-50-version.csv"

QUEUE_TO_LABEL = {
    "Technical Support": "technical",
    "IT Support": "technical",
    "Service Outages and Maintenance": "technical",
    "Billing and Payments": "billing",
    "Returns and Exchanges": "billing",
    "Customer Service": "general",
    "Sales and Pre-Sales": "general",
    "General Inquiry": "general",
}


def prepare(raw: pd.DataFrame) -> pd.DataFrame:
    frame = raw.loc[raw["language"] == "en"].copy()
    frame["label"] = frame["queue"].map(QUEUE_TO_LABEL)
    frame = frame.dropna(subset=["label"])
    subject = frame["subject"].fillna("").astype(str).str.strip()
    body = frame["body"].fillna("").astype(str).str.strip()
    frame["text"] = (subject + " " + body).str.strip()
    frame = frame.loc[frame["text"] != ""]
    frame = frame.drop_duplicates(subset=["text"])
    return frame[["text", "label"]].reset_index(drop=True)


def load_tickets() -> pd.DataFrame:
    cached = ROOT / "data" / "tickets.csv"
    if cached.exists():
        raw = pd.read_csv(cached)
    else:
        path = hf_hub_download(
            repo_id=DATASET_REPO,
            filename=DATASET_FILE,
            revision=DATASET_REVISION,
            repo_type="dataset",
        )
        raw = pd.read_csv(path)
        cached.parent.mkdir(parents=True, exist_ok=True)
        raw.to_csv(cached, index=False)
    return prepare(raw)


def dataset_path() -> Path:
    return ROOT / "data" / "tickets.csv"
