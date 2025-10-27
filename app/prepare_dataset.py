import os
import shutil
from PIL import Image
from sklearn.model_selection import train_test_split

# 数据集根目录
dataset_root = "E:/Trae_store/dataset/trashnet"
# YOLO格式标注文件保存目录
labels_output_dir = "E:/Trae_store/dataset/trashnet_labels"

# 确保数据集根目录和标注输出目录存在
os.makedirs(dataset_root, exist_ok=True)
os.makedirs(labels_output_dir, exist_ok=True)

# 定义新的图片和标签输出目录
images_base_dir = os.path.join(dataset_root, "images")
labels_base_dir = os.path.join(dataset_root, "labels")

# 创建训练、验证、测试目录
for subset in ["train", "val", "test"]:
    os.makedirs(os.path.join(images_base_dir, subset), exist_ok=True)
    os.makedirs(os.path.join(labels_base_dir, subset), exist_ok=True)

# 定义类别映射
class_mapping = {
    "cardboard": 0,  # 可回收物
    "glass": 0,      # 可回收物
    "metal": 0,      # 可回收物
    "paper": 0,      # 可回收物
    "plastic": 0,    # 可回收物
    "trash": 1       # 其他垃圾
}

# 定义YOLO类别名称文件
yolo_names_path = os.path.join(labels_output_dir, "classes.txt")
with open(yolo_names_path, "w") as f:
    f.write("可回收物\n")
    f.write("其他垃圾\n")

print(f"YOLO class names saved to: {yolo_names_path}")

all_image_paths = []
all_class_ids = []

# 遍历每个类别文件夹，收集所有图片路径和对应的类别ID
for class_name, class_id in class_mapping.items():
    class_dir = os.path.join(dataset_root, class_name)
    if not os.path.isdir(class_dir):
        print(f"Warning: Directory {class_dir} not found. Skipping.")
        continue

    print(f"Collecting images for class: {class_name} (ID: {class_id})")

    for image_name in os.listdir(class_dir):
        if image_name.lower().endswith(('.png', '.jpg', '.jpeg')):
            image_path = os.path.join(class_dir, image_name)
            all_image_paths.append(image_path)
            all_class_ids.append(class_id)

# 划分数据集
# 第一次划分：训练集 + 验证集 (80%)，测试集 (20%)
X_train_val, X_test, y_train_val, y_test = train_test_split(all_image_paths, all_class_ids, test_size=0.2, random_state=42, stratify=all_class_ids)

# 第二次划分：训练集 (80% of X_train_val)，验证集 (20% of X_train_val)
X_train, X_val, y_train, y_val = train_test_split(X_train_val, y_train_val, test_size=0.25, random_state=42, stratify=y_train_val) # 0.25 * 0.8 = 0.2

dataset_splits = {
    "train": (X_train, y_train),
    "val": (X_val, y_val),
    "test": (X_test, y_test)
}

print(f"Dataset split: Train={len(X_train)}, Val={len(X_val)}, Test={len(X_test)}")

# 处理每个数据集划分
for subset_name, (image_paths, class_ids) in dataset_splits.items():
    print(f"Processing {subset_name} set...")
    for i, image_path in enumerate(image_paths):
        class_id = class_ids[i]
        image_name = os.path.basename(image_path)
        base_name, ext = os.path.splitext(image_name)
        label_name = base_name + ".txt"

        # 目标图片和标签路径
        target_image_path = os.path.join(images_base_dir, subset_name, image_name)
        target_label_path = os.path.join(labels_base_dir, subset_name, label_name)

        # 复制图片
        shutil.copy(image_path, target_image_path)

        # 生成YOLO格式标签
        try:
            with Image.open(image_path) as img:
                width, height = img.size

            # 假设物体占据整个图片，中心点为(0.5, 0.5)，宽度和高度为1
            # YOLO格式: class_id center_x center_y width height (归一化)
            yolo_line = f"{class_id} 0.5 0.5 1.0 1.0"

            with open(target_label_path, "w") as f:
                f.write(yolo_line)

        except Exception as e:
            print(f"Error processing {image_path}: {e}")

print("Dataset preparation complete. YOLO labels generated and split into train/val/test.")