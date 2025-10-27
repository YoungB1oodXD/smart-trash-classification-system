# 导入TensorFlow和Keras库
import tensorflow as tf
from tensorflow import keras

# 加载MNIST数据集
(x_train, y_train), (x_test, y_test) = keras.datasets.mnist.load_data()

# 为全连接神经网络 (FCN) 预处理数据
x_train_fcn = x_train.reshape(-1, 28 * 28) / 255.0
x_test_fcn = x_test.reshape(-1, 28 * 28) / 255.0

y_train_fcn = keras.utils.to_categorical(y_train, 10)
y_test_fcn = keras.utils.to_categorical(y_test, 10)

# 定义全连接神经网络 (FCN) 模型
def create_fcn_model():
    model = keras.Sequential([
        keras.layers.Dense(256, activation='relu', input_shape=(784,)),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(128, activation='relu'),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(10, activation='softmax')
    ])
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    return model

fcn_model = create_fcn_model()

# 训练FCN模型
fcn_model.fit(x_train_fcn, y_train_fcn, epochs=10, batch_size=128, validation_split=0.2)

# 评估FCN模型
loss_fcn, accuracy_fcn = fcn_model.evaluate(x_test_fcn, y_test_fcn)
print(f"FCN 测试损失: {loss_fcn:.4f}")
print(f"FCN 测试准确率: {accuracy_fcn:.4f}")

# 为卷积神经网络 (CNN) 预处理数据
x_train_cnn = x_train.reshape(-1, 28, 28, 1) / 255.0
x_test_cnn = x_test.reshape(-1, 28, 28, 1) / 255.0

y_train_cnn = keras.utils.to_categorical(y_train, 10)
y_test_cnn = keras.utils.to_categorical(y_test, 10)

# 定义卷积神经网络 (CNN) 模型
def create_cnn_model():
    model = keras.Sequential([
        keras.layers.Conv2D(32, kernel_size=(3, 3), activation='relu', input_shape=(28, 28, 1)),
        keras.layers.MaxPooling2D(pool_size=(2, 2)),
        keras.layers.Conv2D(64, kernel_size=(3, 3), activation='relu'),
        keras.layers.MaxPooling2D(pool_size=(2, 2)),
        keras.layers.Flatten(),
        keras.layers.Dropout(0.5),
        keras.layers.Dense(10, activation='softmax')
    ])
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    return model

cnn_model = create_cnn_model()

# 训练CNN模型
cnn_model.fit(x_train_cnn, y_train_cnn, epochs=10, batch_size=128, validation_split=0.2)

# 评估CNN模型
loss_cnn, accuracy_cnn = cnn_model.evaluate(x_test_cnn, y_test_cnn)
print(f"CNN 测试损失: {loss_cnn:.4f}")
print(f"CNN 测试准确率: {accuracy_cnn:.4f}")

print("\n--- 分类结果 ---")
print(f"全连接神经网络 (FCN) - 测试准确率: {accuracy_fcn:.4f}")
print(f"卷积神经网络 (CNN) - 测试准确率: {accuracy_cnn:.4f}")