import os
from ultralytics import YOLO

# Define paths
dataset_root = 'e:/Trae_store/dataset/trashnet/'
labels_output_dir = 'e:/Trae_store/dataset/trashnet_labels/'

# Define class names (must match the order in classes.txt)
class_names = ['cardboard', 'glass', 'metal', 'paper', 'plastic', 'trash']

# Create a YAML file for YOLO dataset configuration
data_yaml_content = f"""
path: {dataset_root}
train: images/train
val: images/val

nc: {len(class_names)}
names: {class_names}
"""

with open('e:/Trae_store/dataset/trashnet_labels/data.yaml', 'w') as f:
    f.write(data_yaml_content)

print("YOLO dataset configuration file (data.yaml) created.")

# Load a pre-trained YOLOv8n model
model = YOLO('yolov8n.pt')  # You can choose other models like yolov8s.pt, yolov8m.pt, etc.

# Train the model
# We'll use a small number of epochs for demonstration. For better results, increase epochs.
results = model.train(data='e:/Trae_store/dataset/trashnet_labels/data.yaml', epochs=30, imgsz=640, batch=16, patience=10)

print("YOLO model training complete.")