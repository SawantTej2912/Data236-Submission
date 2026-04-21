import pickle

import numpy as np
from sklearn.cluster import KMeans


def main() -> None:
    # Reproducible synthetic customer data
    rng = np.random.default_rng(42)
    annual_income = rng.uniform(15, 150, 200)  # in k$
    spending_score = rng.uniform(1, 100, 200)  # 1-100
    X = np.column_stack((annual_income, spending_score))

    model = KMeans(n_clusters=5, random_state=42, n_init=10)
    model.fit(X)

    model_filename = "customer_kmeans_model_sawanttej.pkl"
    with open(model_filename, "wb") as model_file:
        pickle.dump(model, model_file)

    metadata = {
        "feature_names": ["Annual Income (k$)", "Spending Score (1-100)"],
        "cluster_centers": model.cluster_centers_,
        "data_points": X,
    }
    with open("customer_metadata.pkl", "wb") as metadata_file:
        pickle.dump(metadata, metadata_file)

    print(f"Saved model: {model_filename}")
    print("Saved metadata: customer_metadata.pkl")


if __name__ == "__main__":
    main()
