"""The core ML idea before any library: learn y = w*x + b from data.

Once scikit-learn is installed, this becomes:
    from sklearn.linear_model import LinearRegression
    LinearRegression().fit(X, y)
"""

import numpy as np


def main() -> None:
    rng = np.random.default_rng(0)
    x = rng.uniform(0, 10, 50)
    y = 3 * x + 2 + rng.normal(0, 1, 50)  # true w=3, b=2, plus noise

    w, b = np.polyfit(x, y, deg=1)  # "training"
    print(f"learned w={w:.2f}, b={b:.2f}  (true: w=3, b=2)")
    print(f"prediction for x=5: {w * 5 + b:.2f}")


if __name__ == "__main__":
    main()
