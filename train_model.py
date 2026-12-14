<<<<<<< HEAD

import tensorflow as tf
from tensorflow.keras import layers, models
import json
import os
import shutil

DATASET_PATH = "dataset/color"
TOMATO_PATH = "dataset/tomato_only"

# Select only Tomato folders
tomato_classes = [
    folder for folder in os.listdir(DATASET_PATH)
    if folder.startswith("Tomato")
    and os.path.isdir(os.path.join(DATASET_PATH, folder))
]

print("Tomato folders:", tomato_classes)

# Create tomato-only dataset
os.makedirs(TOMATO_PATH, exist_ok=True)

for folder in tomato_classes:
    source = os.path.join(DATASET_PATH, folder)
    destination = os.path.join(TOMATO_PATH, folder)

    if not os.path.exists(destination):
        shutil.copytree(source, destination)

# Load dataset
IMAGE_SIZE = (128, 128)
BATCH_SIZE = 32

train_data = tf.keras.utils.image_dataset_from_directory(
    TOMATO_PATH,
    validation_split=0.2,
    subset="training",
    seed=123,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE
)

val_data = tf.keras.utils.image_dataset_from_directory(
    TOMATO_PATH,
    validation_split=0.2,
    subset="validation",
    seed=123,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE
)

class_names = train_data.class_names

with open("class_names.json", "w") as f:
    json.dump(class_names, f)

# Create CNN model
model = models.Sequential([
    layers.Input(shape=(128, 128, 3)),
    layers.Rescaling(1./255),
    layers.Conv2D(32, 3, activation="relu"),
    layers.MaxPooling2D(),
    layers.Conv2D(64, 3, activation="relu"),
    layers.MaxPooling2D(),
    layers.Conv2D(128, 3, activation="relu"),
    layers.MaxPooling2D(),
    layers.Flatten(),
    layers.Dense(128, activation="relu"),
    layers.Dense(len(class_names), activation="softmax")
])

# Compile model
model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

# Train model
model.fit(
    train_data,
    validation_data=val_data,
    epochs=10
)

# Save model
model.save("tomato_model.keras")

print("Tomato disease model training completed!")
=======

import tensorflow as tf
from tensorflow.keras import layers, models
import json
import os
import shutil

DATASET_PATH = "dataset/color"
TOMATO_PATH = "dataset/tomato_only"

# Select only Tomato folders
tomato_classes = [
    folder for folder in os.listdir(DATASET_PATH)
    if folder.startswith("Tomato")
    and os.path.isdir(os.path.join(DATASET_PATH, folder))
]

print("Tomato folders:", tomato_classes)

# Create tomato-only dataset
os.makedirs(TOMATO_PATH, exist_ok=True)

for folder in tomato_classes:
    source = os.path.join(DATASET_PATH, folder)
    destination = os.path.join(TOMATO_PATH, folder)

    if not os.path.exists(destination):
        shutil.copytree(source, destination)

# Load dataset
IMAGE_SIZE = (128, 128)
BATCH_SIZE = 32

train_data = tf.keras.utils.image_dataset_from_directory(
    TOMATO_PATH,
    validation_split=0.2,
    subset="training",
    seed=123,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE
)

val_data = tf.keras.utils.image_dataset_from_directory(
    TOMATO_PATH,
    validation_split=0.2,
    subset="validation",
    seed=123,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE
)

class_names = train_data.class_names

with open("class_names.json", "w") as f:
    json.dump(class_names, f)

# Create CNN model
model = models.Sequential([
    layers.Input(shape=(128, 128, 3)),
    layers.Rescaling(1./255),
    layers.Conv2D(32, 3, activation="relu"),
    layers.MaxPooling2D(),
    layers.Conv2D(64, 3, activation="relu"),
    layers.MaxPooling2D(),
    layers.Conv2D(128, 3, activation="relu"),
    layers.MaxPooling2D(),
    layers.Flatten(),
    layers.Dense(128, activation="relu"),
    layers.Dense(len(class_names), activation="softmax")
])

# Compile model
model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

# Train model
model.fit(
    train_data,
    validation_data=val_data,
    epochs=10
)

# Save model
model.save("tomato_model.keras")

print("Tomato disease model training completed!")
>>>>>>> 7d8d6cf91ed2ab59ba037e991e6df584be4f490c
