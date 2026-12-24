import random
import re

import pandas as pd

_TOKEN = re.compile(r"[A-Za-z]+")
_SLANG = ["bro", "pls", "asap", "idk", "tbh", "ngl", "fr", "lowkey"]


def features(texts: pd.Series, model, vocabulary: set[str]) -> pd.DataFrame:
    rows = []
    predictions = model.predict(texts.tolist())
    for text, category in zip(texts.tolist(), predictions, strict=True):
        tokens = [token.lower() for token in _TOKEN.findall(text)]
        oov = [token for token in tokens if token not in vocabulary]
        rows.append(
            {
                "chars": len(text),
                "words": len(tokens),
                "oov_ratio": (len(oov) / len(tokens)) if tokens else 1.0,
                "category": category,
            }
        )
    return pd.DataFrame(rows)


def vocabulary_from(texts: pd.Series) -> set[str]:
    words: set[str] = set()
    for text in texts.tolist():
        words.update(token.lower() for token in _TOKEN.findall(text))
    return words


def degrade(texts: pd.Series, seed: int = 42) -> pd.Series:
    rng = random.Random(seed)
    degraded = []
    for text in texts.tolist():
        tokens = text.split()
        rewritten = []
        for token in tokens:
            if rng.random() < 0.55:
                rewritten.append(rng.choice(_SLANG) + str(rng.randint(10, 99)))
            else:
                rewritten.append(token[: max(1, len(token) - 1)] + "x")
        rewritten.append("zzq" + str(rng.randint(100, 999)))
        cut = rewritten[: max(1, len(rewritten) // 2)]
        degraded.append(" ".join(cut))
    return pd.Series(degraded, index=texts.index)
