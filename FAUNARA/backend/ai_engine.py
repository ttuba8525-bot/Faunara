import numpy as np
import tensorflow as tf
from tensorflow.keras.applications.resnet50 import ResNet50, preprocess_input, decode_predictions
from tensorflow.keras.preprocessing import image
from tensorflow.keras.models import Model
from sklearn.preprocessing import normalize

# Load the full model once
# This includes the top layer for classification
full_model = ResNet50(weights="imagenet")

# Create a feature extraction model sharing the same layers/weights
# "avg_pool" is the name of the GlobalAveragePooling2D layer in ResNet50
feature_extractor = Model(inputs=full_model.input, outputs=full_model.get_layer("avg_pool").output)

def _load_and_process_image(image_path):
    img = image.load_img(image_path, target_size=(224, 224))
    x = image.img_to_array(img)
    x = np.expand_dims(x, axis=0)
    x = preprocess_input(x)
    return x

def classify_animal(image_path):
    """
    Classifies the image using the full ResNet50 model.
    Returns the top prediction class name.
    """
    x = _load_and_process_image(image_path)
    preds = full_model.predict(x)
    decoded = decode_predictions(preds, top=3)[0]
    return decoded[0][1]

def extract_features(image_path):
    """
    Extracts features using the avg_pool layer of the ResNet50 model.
    Returns a normalized feature list.
    """
    x = _load_and_process_image(image_path)
    features = feature_extractor.predict(x)
    features = normalize(features)[0]
    return features.tolist()
