import tensorflow as tf
import os

# Dataset path
dataset_path = "dataset"

# Load training dataset
train_ds = tf.keras.utils.image_dataset_from_directory(
    dataset_path,
    validation_split=0.2,
    subset="training",
    seed=123,
    image_size=(128, 128),
    batch_size=32
)

# Display exact class names
print("Class Names:")
print(train_ds.class_names)

print("\nNumber of Classes:")
print(len(train_ds.class_names))