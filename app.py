import os
import json
import sqlite3
from datetime import datetime
from io import BytesIO

import numpy as np
from PIL import Image
from flask import (
    Flask, render_template, request, jsonify,
    send_file
)
import tensorflow as tf
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "tomato_model.keras")
CLASS_PATH = os.path.join(BASE_DIR, "class_names.json")
DB_PATH = os.path.join(BASE_DIR, "predictions.db")

# Load trained TensorFlow model
model = tf.keras.models.load_model(MODEL_PATH)

# Load class names in the same order used during training
with open(CLASS_PATH, "r", encoding="utf-8") as file:
    class_names = json.load(file)

# Read model input dimensions
IMG_HEIGHT = int(model.input_shape[1])
IMG_WIDTH = int(model.input_shape[2])

latest_prediction = {}


def create_database():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop TEXT,
            disease TEXT,
            confidence REAL,
            date TEXT
        )
    """)

    connection.commit()
    connection.close()


create_database()


def get_disease_info(disease):
    name = disease.replace("___", " - ").replace("_", " ")

    descriptions = {
        "healthy": "The crop leaf appears healthy.",
        "septoria leaf spot": "Septoria leaf spot is a fungal disease.",
        "early blight": "Early blight is a fungal disease.",
        "late blight": "Late blight is a serious plant disease.",
        "bacterial spot": "Bacterial spot affects leaves and fruits.",
        "leaf mold": "Leaf mold is a fungal leaf disease.",
        "powdery mildew": "Powdery mildew is a fungal disease."
    }

    symptoms = {
        "healthy": "No visible disease symptoms detected.",
        "septoria leaf spot": "Small circular spots with dark edges may appear on leaves.",
        "early blight": "Dark spots with concentric rings may appear.",
        "late blight": "Dark water-soaked patches may develop on leaves.",
        "bacterial spot": "Small dark spots may appear on leaves.",
        "leaf mold": "Yellow patches and mold growth may occur.",
        "powdery mildew": "White powder-like patches may appear."
    }

    lower_name = name.lower()

    description = "The detected class is " + name + ". Consult an agricultural expert for confirmation."
    symptom = "Observe the leaves for discoloration, spots and unusual growth."

    for key in descriptions:
        if key in lower_name:
            description = descriptions[key]
            symptom = symptoms[key]
            break

    treatment = (
        "Remove badly affected plant parts, maintain proper spacing, "
        "avoid excess watering and seek local agricultural advice "
        "before applying any pesticide or fungicide."
    )

    if "healthy" in lower_name:
        treatment = (
            "Continue proper watering, balanced nutrition and regular crop monitoring."
        )

    return description, symptom, treatment


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    global latest_prediction

    if "file" not in request.files:
        return jsonify({"error": "Please upload a leaf image."}), 400

    image_file = request.files["file"]
    crop = request.form.get("crop", "")

    if not crop:
        return jsonify({"error": "Please select a crop."}), 400

    if image_file.filename == "":
        return jsonify({"error": "No image selected."}), 400

    try:
        image = Image.open(image_file.stream).convert("RGB")
        image = image.resize((IMG_WIDTH, IMG_HEIGHT))

        image_array = np.array(image, dtype=np.float32)
        image_array = np.expand_dims(image_array, axis=0)

        # Use this normalization only if training images were
        # normalized to the 0-1 range.
        image_array = image_array / 255.0

        predictions = model.predict(image_array, verbose=0)
        probabilities = predictions[0]

        predicted_index = int(np.argmax(probabilities))

        if predicted_index >= len(class_names):
            raise ValueError("Class names do not match the model output.")

        disease = class_names[predicted_index]
        confidence = float(probabilities[predicted_index]) * 100

        description, symptoms, treatment = get_disease_info(disease)

        date = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

        latest_prediction = {
            "crop": crop,
            "disease": disease,
            "confidence": round(confidence, 2),
            "description": description,
            "symptoms": symptoms,
            "treatment": treatment,
            "date": date
        }

        connection = sqlite3.connect(DB_PATH)
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO predictions (crop, disease, confidence, date)
            VALUES (?, ?, ?, ?)
        """, (crop, disease, confidence, date))

        connection.commit()
        connection.close()

        return jsonify(latest_prediction)

    except Exception as error:
        return jsonify({"error": str(error)}), 500


@app.route("/history_page")
def history_page():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT crop, disease, confidence, date
        FROM predictions
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    connection.close()

    return render_template("history.html", records=records)


@app.route("/download_report")
def download_report():

    if not latest_prediction:
        return "Please make a prediction first.", 400

    data = latest_prediction

    pdf_buffer = BytesIO()
    pdf = canvas.Canvas(pdf_buffer, pagesize=A4)

    width, height = A4
    y = height - 70

    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, y, "Crop Disease Detection Report")

    y -= 45
    pdf.setFont("Helvetica", 12)

    details = [
        "Crop: " + data["crop"],
        "Disease: " + data["disease"],
        "Confidence: " + str(data["confidence"]) + "%",
        "Date: " + data["date"],
        "",
        "Description:",
        data["description"],
        "",
        "Symptoms:",
        data["symptoms"],
        "",
        "Suggested Management:",
        data["treatment"]
    ]

    for line in details:
        if y < 60:
            pdf.showPage()
            y = height - 60
            pdf.setFont("Helvetica", 12)

        pdf.drawString(50, y, line[:100])
        y -= 23

    pdf.save()
    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="Crop_Disease_Report.pdf",
        mimetype="application/pdf"
    )


if __name__ == "__main__":
    app.run(debug=True)
