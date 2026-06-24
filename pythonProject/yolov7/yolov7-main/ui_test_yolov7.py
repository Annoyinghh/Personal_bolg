import sys
import os
import shutil
import subprocess
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel, QFileDialog,
    QVBoxLayout, QMessageBox
)
from PyQt5.QtGui import QPixmap, QPalette, QBrush, QFont
from PyQt5.QtCore import Qt


class ImagePopup(QWidget):
    def __init__(self, image_path):
        super().__init__()
        self.setWindowTitle("检测结果查看")
        self.setGeometry(200, 200, 800, 600)
        label = QLabel(self)
        pixmap = QPixmap(image_path)
        label.setPixmap(pixmap.scaled(800, 600, Qt.KeepAspectRatio))
        label.setAlignment(Qt.AlignCenter)
        layout = QVBoxLayout()
        layout.addWidget(label)
        self.setLayout(layout)


class YOLOv7Tester(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YOLOv7 模型测试界面")
        self.setFixedSize(800, 600)

        # 设置背景图片
        self.set_background("background.png")

        # 字体设置
        label_font = QFont("微软雅黑", 12)
        button_font = QFont("微软雅黑", 11, QFont.Bold)

        # UI 元素
        self.model_label = QLabel("未选择模型")
        self.model_label.setStyleSheet("color: white;")
        self.model_label.setFont(label_font)

        self.image_label = QLabel("未选择图像")
        self.image_label.setStyleSheet("color: white;")
        self.image_label.setFont(label_font)

        self.choose_model_btn = QPushButton("选择模型")
        self.choose_model_btn.setFont(button_font)

        self.choose_img_btn = QPushButton("选择图片")
        self.choose_img_btn.setFont(button_font)

        self.run_btn = QPushButton("开始检测")
        self.run_btn.setFont(button_font)
        self.run_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")

        self.choose_model_btn.clicked.connect(self.choose_model)
        self.choose_img_btn.clicked.connect(self.choose_image)
        self.run_btn.clicked.connect(self.run_detection)

        # 布局
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.addWidget(self.model_label)
        layout.addWidget(self.choose_model_btn)
        layout.addWidget(self.image_label)
        layout.addWidget(self.choose_img_btn)
        layout.addWidget(self.run_btn)

        layout.setAlignment(Qt.AlignCenter)
        self.setLayout(layout)

        self.model_path = ""
        self.image_path = ""

    def set_background(self, image_path):
        if os.path.exists(image_path):
            palette = QPalette()
            pixmap = QPixmap(image_path).scaled(self.size(), Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            palette.setBrush(QPalette.Window, QBrush(pixmap))
            self.setPalette(palette)
        else:
            print("背景图片未找到：", image_path)

    def choose_model(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "选择.pt模型文件", "", "Model Files (*.pt)")
        if file_path:
            self.model_path = file_path
            self.model_label.setText(f"模型: {os.path.basename(file_path)}")

    def choose_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "选择测试图片", "", "Images (*.jpg *.png *.jpeg)")
        if file_path:
            self.image_path = file_path
            self.image_label.setText(f"图片: {os.path.basename(file_path)}")

    def run_detection(self):
        if not self.model_path or not self.image_path:
            self.show_error_message("请先选择模型和图片")
            return

        # 清空并创建检测结果文件夹
        result_dir = "runs/detect/exp"
        if os.path.exists(result_dir):
            shutil.rmtree(result_dir)
        os.makedirs(result_dir)

        # 调用YOLOv7检测
        command = [
            sys.executable,
            "detect.py",
            "--weights", self.model_path,
            "--img", "640",
            "--conf", "0.25",
            "--source", self.image_path,
            "--project", "runs/detect",
            "--name", "exp",
            "--exist-ok"
        ]

        try:
            subprocess.run(command, check=True)
        except subprocess.CalledProcessError:
            self.show_error_message("检测过程中出错")
            return

        # 显示结果图片（output.jpg）
        result_img_path = os.path.join(result_dir, "output.jpg")
        if os.path.exists(result_img_path):
            self.popup = ImagePopup(result_img_path)
            self.popup.show()
        else:
            self.show_error_message("未找到检测结果 output.jpg")

    def show_error_message(self, message):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Critical)
        msg.setText(message)
        msg.setWindowTitle("错误")
        msg.exec_()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = YOLOv7Tester()
    window.show()
    sys.exit(app.exec_())
