import tensorflow as tf
from tensorflow import keras
import sys
sys.stdout.reconfigure(encoding='utf-8')

# 加载MNIST数据集
(x_train, y_train), (x_test, y_test) = keras.datasets.mnist.load_data()

# 数据预处理：展平图像并归一化到0-1范围
x_train = x_train.reshape(-1, 28 * 28) / 255.0
x_test = x_test.reshape(-1, 28 * 28) / 255.0

# 将标签转换为one-hot编码
y_train = keras.utils.to_categorical(y_train, 10)
y_test = keras.utils.to_categorical(y_test, 10)

print(f"x_train 形状: {x_train.shape}")
print(f"y_train 形状: {y_train.shape}")
print(f"x_test 形状: {x_test.shape}")
print(f"y_test 形状: {y_test.shape}")

# 构建简单的三层全连接神经网络模型
model = keras.Sequential([
    keras.layers.Dense(128, activation='relu', input_shape=(784,)), # 第一个隐藏层
    keras.layers.Dense(64, activation='relu'), # 第二个隐藏层
    keras.layers.Dense(10, activation='softmax') # 输出层
])

# 编译模型
model.compile(optimizer='adam',
              loss='categorical_crossentropy',
              metrics=['accuracy'])

model.summary()

# 训练模型
history = model.fit(x_train, y_train, epochs=10, batch_size=128, validation_split=0.2)

# 评估模型
loss, accuracy = model.evaluate(x_test, y_test, verbose=2)
print(f"测试损失: {loss:.4f}")
print(f"测试准确率: {accuracy:.4f}")