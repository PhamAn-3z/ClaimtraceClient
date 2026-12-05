import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score, f1_score
from sklearn.model_selection import train_test_split

import claimtrace


def main() -> None:
    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data,
        iris.target,
        test_size=0.25,
        random_state=42,
        stratify=iris.target,
    )

    with claimtrace.start_run(name="iris-logreg") as run:
        model = LogisticRegression(max_iter=200, random_state=42)
        model.fit(X_train, y_train)

        y_pred = model.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average="weighted")

        run.log_metric("accuracy", acc)
        run.log_metric("f1_score", f1)

        fig, ax = plt.subplots(figsize=(6, 5))
        ConfusionMatrixDisplay.from_predictions(
            y_test,
            y_pred,
            display_labels=iris.target_names,
            cmap="Blues",
            ax=ax,
        )
        ax.set_title("Iris LogisticRegression Confusion Matrix")
        fig.tight_layout()

        run.log_figure(fig, name="confusion_matrix.png")
        plt.close(fig)

        print(f"accuracy={acc:.4f}, f1_score={f1:.4f}")


if __name__ == "__main__":
    main()
