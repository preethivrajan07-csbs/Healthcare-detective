#!/usr/bin/env python
"""Train models for all diseases."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config import DISEASES  # noqa: E402
from src.models.train import train_disease  # noqa: E402


def main() -> None:
    for disease in DISEASES:
        train_disease(disease)
    print("All models trained and saved to models/")


if __name__ == "__main__":
    main()
