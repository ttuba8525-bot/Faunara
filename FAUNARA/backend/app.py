from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
import os
import json
import uuid
from knn_tabular import load_knn_model
import pandas as pd

# -------- Project Imports --------
from database import init_db, add_animal, get_all_animals
from ai_engine import extract_features, classify_animal
from similarity import find_most_similar
from gemini_service import get_habitat_and_facts, identify_animal_from_image

# -------- App Setup --------
app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FRONTEND_FOLDER = os.path.abspath(
    os.path.join(BASE_DIR, "../frontend")
)

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# -------- Database Init --------
with app.app_context():
    init_db()

# -------- Frontend Routes --------
@app.route("/")
def serve_index():
    return send_from_directory(FRONTEND_FOLDER, "index.html")

@app.route("/<path:path>")
def serve_static_files(path):
    return send_from_directory(FRONTEND_FOLDER, path)

# -------- Health Check --------
@app.route("/health")
def health():
    return jsonify({"status": "ok"})

# -------- Image Classification API --------
@app.route("/api/classify_image", methods=["POST"])
def classify_image():

    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["image"]
    filename = secure_filename(file.filename)

    unique_name = f"{uuid.uuid4()}_{filename}"
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    file.save(filepath)

    # 1️⃣ Extract image features
    query_features = extract_features(filepath)

    # 2️⃣ Compare with database
    rows = get_all_animals()
    # row = (id, name, image_path, feature_vector)
    # feature_vector is at index 3
    db_vectors = [json.loads(row[3]) for row in rows if row[3]]

    best_idx, best_score = find_most_similar(query_features, db_vectors)
    SIMILARITY_THRESHOLD = 0.80

    animal_name = None

    # 3️⃣ If known animal (Match found)
    if best_idx != -1 and best_score >= SIMILARITY_THRESHOLD:
        row = rows[best_idx]
        animal_name = row[1]
    else:
        # 4️⃣ New animal (ImageNet Classification)
        animal_name = classify_animal(filepath)
        
        # Add to DB with minimal info (just name & image)
        add_animal(
            name=animal_name,
            image_path=filepath,
            feature_vector=query_features
        )

    # 5️⃣ Dynamic Enrichment (Always ask Gemini)
    habitat, facts = get_habitat_and_facts(animal_name)

    return jsonify({
        "id": None,
        "name": animal_name,
        "habitat": habitat,
        "facts": facts,
        "attributes": {},  # Attribute generation removed in new service
        "image_path": filepath,
        "source": "gemini_dynamic"
    })

# -------- Improve FAUNARA (Learning Mode) --------
@app.route("/api/animals", methods=["POST"])
def add_animal_api():

    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    image_file = request.files["image"]
    filename = secure_filename(image_file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    image_file.save(filepath)

    name = request.form.get("name")
    
    feature_vector = extract_features(filepath)

    add_animal(
        name=name,
        image_path=filepath,
        feature_vector=feature_vector
    )

    return jsonify({
        "message": "Animal added successfully",
        "name": name
    })

# -------- Gemini AI Integration --------
@app.route("/api/generate_info", methods=["POST"])
def generate_info_api():
    data = request.json
    name = data.get("name")
    
    if not name:
        return jsonify({"error": "Name is required"}), 400

    habitat, facts = get_habitat_and_facts(name)
    return jsonify({
        "habitat": habitat,
        "facts": facts,
        "attributes": {}
    })

@app.route("/api/classify_attributes", methods=["POST"])
def classify_attributes_api():
    try:
        attributes = request.json["attributes"]

        feature_columns = [
            "hair", "feathers", "eggs", "milk", "airborne",
            "aquatic", "predator", "toothed", "backbone",
            "breathes", "venomous", "fins", "legs",
            "tail", "domestic", "catsize"
        ]

        model = load_knn_model()

        input_df = pd.DataFrame(
            [[attributes[col] for col in feature_columns]],
            columns=feature_columns
        )

        prediction = model.predict(input_df)[0]

        class_map = {
            1: "Mammal",
            2: "Bird",
            3: "Reptile",
            4: "Fish",
            5: "Amphibian",
            6: "Bug",
            7: "Invertebrate"
        }

        return jsonify({
            "name": class_map.get(prediction, "Unknown")
        })

    except Exception as e:
        print("❌ TABULAR CLASSIFICATION ERROR:", e)
        return jsonify({"error": str(e)}), 500


# -------- Run Server --------
if __name__ == "__main__":
    app.run(debug=True)
