import os
import pickle

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

MODEL_FILE = "customer_kmeans_model_sawanttej.pkl"
METADATA_FILE = "customer_metadata.pkl"


@st.cache_resource
def load_resources(model_file: str, metadata_file: str):
    if not os.path.exists(model_file) or not os.path.exists(metadata_file):
        st.error("Model/metadata files not found. Run train_customer_model.py first.")
        return None, None

    with open(model_file, "rb") as model_fp:
        model = pickle.load(model_fp)

    with open(metadata_file, "rb") as metadata_fp:
        metadata = pickle.load(metadata_fp)

    return model, metadata


st.title("Customer Segmentation with K-Means")
st.write("Predict the cluster for a new customer profile.")

model, metadata = load_resources(MODEL_FILE, METADATA_FILE)

if model is not None and metadata is not None:
    feature_names = metadata["feature_names"]
    data_points = np.array(metadata["data_points"])

    st.sidebar.header("Customer Inputs")
    annual_income = st.sidebar.slider(feature_names[0], 15, 150, 60)
    spending_score = st.sidebar.slider(feature_names[1], 1, 100, 50)

    user_input = np.array([[annual_income, spending_score]])
    predicted_cluster = int(model.predict(user_input)[0])

    st.metric(label="Predicted Cluster ID", value=predicted_cluster)

    fig, ax = plt.subplots(figsize=(8, 6))
    all_clusters = model.predict(data_points)

    scatter = ax.scatter(
        data_points[:, 0],
        data_points[:, 1],
        c=all_clusters,
        cmap="tab10",
        alpha=0.7,
        s=30,
    )
    ax.scatter(
        annual_income,
        spending_score,
        color="red",
        s=160,
        edgecolors="black",
        marker="X",
        label="Predicted Customer",
    )
    ax.set_title("Simulated Customer Segments")
    ax.set_xlabel(feature_names[0])
    ax.set_ylabel(feature_names[1])
    ax.legend()
    plt.colorbar(scatter, ax=ax, label="Cluster ID")

    st.pyplot(fig)
