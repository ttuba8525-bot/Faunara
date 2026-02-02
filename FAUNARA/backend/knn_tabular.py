import os
import pandas as pd
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(BASE_DIR, "zoo.csv")
MODEL_PATH = os.path.join(BASE_DIR, "knn_zoo_model.pkl")

FEATURE_COLUMNS = [
    "hair", "feathers", "eggs", "milk", "airborne",
    "aquatic", "predator", "toothed", "backbone",
    "breathes", "venomous", "fins", "legs",
    "tail", "domestic", "catsize"
]

def train_knn_model():
    df = pd.read_csv(DATASET_PATH)

    # drop animal name
    df = df.drop(columns=["animal_name"], errors="ignore")


    X = df[FEATURE_COLUMNS]
    y = df["type"]

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("knn", KNeighborsClassifier(
            n_neighbors=5,
            metric="euclidean",
            weights="distance"
        ))
    ])

    model.fit(X, y)
    joblib.dump(model, MODEL_PATH)

    print("✅ KNN Zoo model trained successfully")

def load_knn_model():
    if not os.path.exists(MODEL_PATH):
        train_knn_model()
    return joblib.load(MODEL_PATH)
