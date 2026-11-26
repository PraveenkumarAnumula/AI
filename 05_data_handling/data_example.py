"""Files, JSON, CSV, numpy, and pandas."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)

    # JSON: write a dict, read it back
    people = [{"name": "Ana", "score": 88}, {"name": "Ben", "score": 72}]
    json_path = DATA_DIR / "people.json"
    json_path.write_text(json.dumps(people, indent=2))
    print("from JSON:", json.loads(json_path.read_text()))

    # pandas: DataFrame -> CSV -> DataFrame
    df = pd.DataFrame(people)
    csv_path = DATA_DIR / "people.csv"
    df.to_csv(csv_path, index=False)
    df = pd.read_csv(csv_path)
    print(df)
    print("mean score:", df["score"].mean())

    # numpy: fast math on whole arrays
    scores = df["score"].to_numpy()
    print("normalized:", np.round((scores - scores.mean()) / scores.std(), 2))


if __name__ == "__main__":
    main()
