<<<<<<< HEAD

from flask import Flask, render_template, request, send_file, jsonify
import tensorflow as tf
import json
import numpy as np
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import io
import textwrap
from datetime import datetime

app = Flask(__name__)

# LOAD MODEL AND CLASS NAMES

model = tf.keras.models.load_model("tomato_model.keras")

with open("class_names.json", "r") as file:
    class_names = json.load(file)

# DISEASE INFORMATION

disease_info = {
    "Tomato___Early_blight": {
        "description": "Early Blight is a fungal disease.",
        "symptoms": "Dark brown spots with circular rings appear on older leaves.",
        "prevention": "Avoid overhead watering and maintain proper plant spacing.",
        "treatment": "Remove infected leaves and apply suitable fungicide."
    },

    "Tomato___Late_blight": {
        "description": "Late Blight is a serious disease.",
        "symptoms": "Dark water-soaked spots appear on leaves and stems.",
        "prevention": "Avoid excess moisture and provide good air circulation.",
        "treatment": "Remove infected plants and use recommended fungicide."
    },

    "Tomato___Leaf_Mold": {
        "description": "Leaf Mold is a fungal disease.",
        "symptoms": "Yellow patches and mold appear on leaves.",
        "prevention": "Reduce humidity and provide enough plant spacing.",
        "treatment": "Remove affected leaves and improve air circulation."
    },

    "Tomato___Septoria_leaf_spot": {
        "description": "Septoria Leaf Spot is a fungal disease.",
        "symptoms": "Small circular spots with dark edges appear on leaves.",
        "prevention": "Avoid wetting leaves and remove infected plant debris.",
        "treatment": "Remove affected leaves and use recommended fungicide."
    },

    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "description": "Spider mites are tiny pests.",
        "symptoms": "Leaves develop yellow spots and fine webbing.",
        "prevention": "Monitor plants regularly and maintain proper watering.",
        "treatment": "Remove heavily affected leaves and use an appropriate miticide."
    },

    "Tomato___Target_Spot": {
        "description": "Target Spot is a fungal disease.",
        "symptoms": "Brown circular spots with concentric rings appear on leaves.",
        "prevention": "Maintain proper spacing and avoid excess leaf moisture.",
        "treatment": "Remove infected leaves and apply suitable fungicide."
    },

    "Tomato___Tomato_mosaic_virus": {
        "description": "Tomato Mosaic Virus is a viral disease.",
        "symptoms": "Leaves show mosaic-like light and dark green patterns.",
        "prevention": "Use disease-free seeds and sanitize gardening tools.",
        "treatment": "Remove infected plants and disinfect tools."
    },

    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "description": "Tomato Yellow Leaf Curl is a viral disease.",
        "symptoms": "Leaves curl upward, turn yellow and plant growth becomes stunted.",
        "prevention": "Control whiteflies and use healthy seedlings.",
        "treatment": "Remove infected plants and control whiteflies."
    },

    "Tomato___healthy": {
        "description": "The tomato plant appears healthy.",
        "symptoms": "No visible disease symptoms detected.",
        "prevention": "Continue proper watering, sunlight and plant care.",
        "treatment": "No disease treatment is required."
    }
}

# STORE PREDICTION HISTORY

prediction_history = []
latest_report = None

# HOME PAGE

@app.route("/")
def home():
    return render_template("index.html")


# PREDICT DISEASE

@app.route("/predict", methods=["POST"])
def predict():

    global latest_report

    try:
        crop = request.form.get("crop", "Tomato")

        if crop != "Tomato":
            return jsonify({
                "error": "Currently, only Tomato disease detection is supported."
            }), 400

        image_file = request.files.get("image")

        if image_file is None:
            image_file = request.files.get("file")

        if image_file is None or image_file.filename == "":
            return jsonify({"error": "Please upload an image."}), 400

        image = Image.open(image_file).convert("RGB")
        image = image.resize((128, 128))

        image_array = np.array(image) / 255.0
        image_array = np.expand_dims(image_array, axis=0)

        predictions = model.predict(image_array, verbose=0)

        predicted_index = int(np.argmax(predictions[0]))
        confidence = float(np.max(predictions[0])) * 100

        disease = class_names[predicted_index]

        info = disease_info.get(disease, {
            "description": "Disease information unavailable.",
            "symptoms": "Consult an agricultural expert.",
            "prevention": "Maintain proper crop care.",
            "treatment": "Consult an agricultural expert."
        })

        latest_report = {
            "crop": crop,
            "disease": disease,
            "confidence": f"{confidence:.2f}%",
            "description": info["description"],
            "symptoms": info["symptoms"],
            "prevention": info["prevention"],
            "treatment": info["treatment"],
            "date": datetime.now().strftime("%d-%m-%Y %I:%M %p")
        }

        prediction_history.append(latest_report.copy())

        return jsonify(latest_report)

    except Exception as e:
        print("Prediction Error:", e)
        return jsonify({"error": str(e)}), 500


# VIEW PREDICTION HISTORY

@app.route("/history")
def history():
    return jsonify(list(reversed(prediction_history)))


# HISTORY PAGE

@app.route("/history_page")
def history_page():
    return render_template("history.html")


# CLEAR HISTORY

@app.route("/clear_history", methods=["POST"])
def clear_history():

    prediction_history.clear()

    return jsonify({
        "message": "History cleared successfully!"
    })


# DOWNLOAD PDF REPORT

@app.route("/download_report")
def download_report():

    global latest_report

    if latest_report is None:
        return "Please predict a disease first.", 400

    pdf_buffer = io.BytesIO()

    pdf = canvas.Canvas(pdf_buffer, pagesize=A4)

    width, height = A4
    y = height - 60

    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, y, "Crop Disease Detection Report")

    y -= 50

    report_fields = [
        ("Crop", latest_report["crop"]),
        ("Disease", latest_report["disease"]),
        ("Confidence", latest_report["confidence"]),
        ("Description", latest_report["description"]),
        ("Symptoms", latest_report["symptoms"]),
        ("Prevention", latest_report["prevention"]),
        ("Treatment", latest_report["treatment"]),
        ("Date", latest_report["date"])
    ]

    for heading, value in report_fields:

        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, heading + ":")

        y -= 20

        pdf.setFont("Helvetica", 11)

        lines = textwrap.wrap(str(value), width=85)

        for line in lines:

            if y < 60:
                pdf.showPage()
                y = height - 60

            pdf.drawString(60, y, line)
            y -= 18

        y -= 10

    pdf.save()
    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="Crop_Disease_Report.pdf",
        mimetype="application/pdf"
    )


# RUN APPLICATION

if __name__ == "__main__":
    app.run(debug=True)
=======

from flask import Flask, render_template, request, send_file, jsonify
import tensorflow as tf
import json
import numpy as np
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import io
import textwrap
from datetime import datetime

app = Flask(__name__)

# LOAD MODEL AND CLASS NAMES

model = tf.keras.models.load_model("tomato_model.keras")

with open("class_names.json", "r") as file:
    class_names = json.load(file)

# DISEASE INFORMATION

disease_info = {
    "Tomato___Early_blight": {
        "description": "Early Blight is a fungal disease.",
        "symptoms": "Dark brown spots with circular rings appear on older leaves.",
        "prevention": "Avoid overhead watering and maintain proper plant spacing.",
        "treatment": "Remove infected leaves and apply suitable fungicide."
    },

    "Tomato___Late_blight": {
        "description": "Late Blight is a serious disease.",
        "symptoms": "Dark water-soaked spots appear on leaves and stems.",
        "prevention": "Avoid excess moisture and provide good air circulation.",
        "treatment": "Remove infected plants and use recommended fungicide."
    },

    "Tomato___Leaf_Mold": {
        "description": "Leaf Mold is a fungal disease.",
        "symptoms": "Yellow patches and mold appear on leaves.",
        "prevention": "Reduce humidity and provide enough plant spacing.",
        "treatment": "Remove affected leaves and improve air circulation."
    },

    "Tomato___Septoria_leaf_spot": {
        "description": "Septoria Leaf Spot is a fungal disease.",
        "symptoms": "Small circular spots with dark edges appear on leaves.",
        "prevention": "Avoid wetting leaves and remove infected plant debris.",
        "treatment": "Remove affected leaves and use recommended fungicide."
    },

    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "description": "Spider mites are tiny pests.",
        "symptoms": "Leaves develop yellow spots and fine webbing.",
        "prevention": "Monitor plants regularly and maintain proper watering.",
        "treatment": "Remove heavily affected leaves and use an appropriate miticide."
    },

    "Tomato___Target_Spot": {
        "description": "Target Spot is a fungal disease.",
        "symptoms": "Brown circular spots with concentric rings appear on leaves.",
        "prevention": "Maintain proper spacing and avoid excess leaf moisture.",
        "treatment": "Remove infected leaves and apply suitable fungicide."
    },

    "Tomato___Tomato_mosaic_virus": {
        "description": "Tomato Mosaic Virus is a viral disease.",
        "symptoms": "Leaves show mosaic-like light and dark green patterns.",
        "prevention": "Use disease-free seeds and sanitize gardening tools.",
        "treatment": "Remove infected plants and disinfect tools."
    },

    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "description": "Tomato Yellow Leaf Curl is a viral disease.",
        "symptoms": "Leaves curl upward, turn yellow and plant growth becomes stunted.",
        "prevention": "Control whiteflies and use healthy seedlings.",
        "treatment": "Remove infected plants and control whiteflies."
    },

    "Tomato___healthy": {
        "description": "The tomato plant appears healthy.",
        "symptoms": "No visible disease symptoms detected.",
        "prevention": "Continue proper watering, sunlight and plant care.",
        "treatment": "No disease treatment is required."
    }
}

# STORE PREDICTION HISTORY

prediction_history = []
latest_report = None

# HOME PAGE

@app.route("/")
def home():
    return render_template("index.html")


# PREDICT DISEASE

@app.route("/predict", methods=["POST"])
def predict():

    global latest_report

    try:
        crop = request.form.get("crop", "Tomato")

        if crop != "Tomato":
            return jsonify({
                "error": "Currently, only Tomato disease detection is supported."
            }), 400

        image_file = request.files.get("image")

        if image_file is None:
            image_file = request.files.get("file")

        if image_file is None or image_file.filename == "":
            return jsonify({"error": "Please upload an image."}), 400

        image = Image.open(image_file).convert("RGB")
        image = image.resize((128, 128))

        image_array = np.array(image) / 255.0
        image_array = np.expand_dims(image_array, axis=0)

        predictions = model.predict(image_array, verbose=0)

        predicted_index = int(np.argmax(predictions[0]))
        confidence = float(np.max(predictions[0])) * 100

        disease = class_names[predicted_index]

        info = disease_info.get(disease, {
            "description": "Disease information unavailable.",
            "symptoms": "Consult an agricultural expert.",
            "prevention": "Maintain proper crop care.",
            "treatment": "Consult an agricultural expert."
        })

        latest_report = {
            "crop": crop,
            "disease": disease,
            "confidence": f"{confidence:.2f}%",
            "description": info["description"],
            "symptoms": info["symptoms"],
            "prevention": info["prevention"],
            "treatment": info["treatment"],
            "date": datetime.now().strftime("%d-%m-%Y %I:%M %p")
        }

        prediction_history.append(latest_report.copy())

        return jsonify(latest_report)

    except Exception as e:
        print("Prediction Error:", e)
        return jsonify({"error": str(e)}), 500


# VIEW PREDICTION HISTORY

@app.route("/history")
def history():
    return jsonify(list(reversed(prediction_history)))


# HISTORY PAGE

@app.route("/history_page")
def history_page():
    return render_template("history.html")


# CLEAR HISTORY

@app.route("/clear_history", methods=["POST"])
def clear_history():

    prediction_history.clear()

    return jsonify({
        "message": "History cleared successfully!"
    })


# DOWNLOAD PDF REPORT

@app.route("/download_report")
def download_report():

    global latest_report

    if latest_report is None:
        return "Please predict a disease first.", 400

    pdf_buffer = io.BytesIO()

    pdf = canvas.Canvas(pdf_buffer, pagesize=A4)

    width, height = A4
    y = height - 60

    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, y, "Crop Disease Detection Report")

    y -= 50

    report_fields = [
        ("Crop", latest_report["crop"]),
        ("Disease", latest_report["disease"]),
        ("Confidence", latest_report["confidence"]),
        ("Description", latest_report["description"]),
        ("Symptoms", latest_report["symptoms"]),
        ("Prevention", latest_report["prevention"]),
        ("Treatment", latest_report["treatment"]),
        ("Date", latest_report["date"])
    ]

    for heading, value in report_fields:

        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, heading + ":")

        y -= 20

        pdf.setFont("Helvetica", 11)

        lines = textwrap.wrap(str(value), width=85)

        for line in lines:

            if y < 60:
                pdf.showPage()
                y = height - 60

            pdf.drawString(60, y, line)
            y -= 18

        y -= 10

    pdf.save()
    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="Crop_Disease_Report.pdf",
        mimetype="application/pdf"
    )


# RUN APPLICATION

if __name__ == "__main__":
    app.run(debug=True)
>>>>>>> 7d8d6cf91ed2ab59ba037e991e6df584be4f490c
