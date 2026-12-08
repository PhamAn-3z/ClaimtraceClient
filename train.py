import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import ConfusionMatrixDisplay, f1_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

import claimtrace


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(base_dir, "measurements.csv")
    fig_path = os.path.join(base_dir, "confusion_matrix.png")

    df = pd.read_csv(dataset_path)
    X = df.drop(columns=["label"])
    y = df["label"]

    # Chia train/test 80/20 có stratify trước khi chuẩn hóa để tránh data leakage
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=40,
        stratify=y,
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    with claimtrace.start_run(name="measurements-rf") as run:
        run.use_dataset(dataset_path, name="measurements.csv")

        model = RandomForestClassifier(n_estimators=150, random_state=40)
        model.fit(X_train_scaled, y_train)

        y_pred = model.predict(X_test_scaled)
        avg = "binary" if y.nunique() == 2 else "weighted"
        f1 = f1_score(y_test, y_pred, average=avg)

        run.log_metric("f1_score", f1, dataset_split="test", sample_size_n=len(y_test))

        fig, ax = plt.subplots(figsize=(6, 5))
        ConfusionMatrixDisplay.from_predictions(
            y_test,
            y_pred,
            cmap="Blues",
            ax=ax,
        )
        ax.set_title("RandomForest Confusion Matrix (Test 20%)")
        fig.tight_layout()
        fig.savefig(fig_path, dpi=150, bbox_inches="tight")
        plt.close(fig)

        run.log_figure(fig_path, name="confusion_matrix.png")

        print(f"Test size={len(y_test)}, f1_score={f1:.4f}, saved={fig_path}")


if __name__ == "__main__":
    main()
