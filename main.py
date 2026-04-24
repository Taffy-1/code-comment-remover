import sys
import os
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QFileDialog, QListWidget)
from PyQt6.QtCore import Qt
from pygments.lexers import get_lexer_for_filename
from pygments.lexers.special import TextLexer
from pygments.token import Comment
from pygments import lex

class CustomTitleBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        layout = QHBoxLayout()
        layout.setContentsMargins(15, 10, 15, 10)
        
        self.title_label = QLabel("代码文件注释批量清理工具 (词法分析版)")
        self.title_label.setObjectName("titleLabel")
        
        self.btn_min = QPushButton("—")
        self.btn_min.setFixedSize(30, 30)
        self.btn_min.setObjectName("minButton")
        self.btn_min.clicked.connect(self.parent.showMinimized)
        
        self.btn_close = QPushButton("✕")
        self.btn_close.setFixedSize(30, 30)
        self.btn_close.setObjectName("closeButton")
        self.btn_close.clicked.connect(self.parent.close)
        
        layout.addWidget(self.title_label)
        layout.addStretch()
        layout.addWidget(self.btn_min)
        layout.addWidget(self.btn_close)
        
        self.setLayout(layout)
        self.start_pos = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.start_pos is not None:
            delta = event.globalPosition().toPoint() - self.start_pos
            self.parent.move(self.parent.pos() + delta)
            self.start_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self.start_pos = None

class CommentRemoverApp(QWidget):
    def __init__(self):
        super().__init__()
        self.files = []
        self.initUI()

    def initUI(self):
        self.setAcceptDrops(True)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(600, 450)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)

        self.container = QWidget()
        self.container.setObjectName("container")

        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(0, 0, 0, 20)
        container_layout.setSpacing(10)

        self.title_bar = CustomTitleBar(self)
        container_layout.addWidget(self.title_bar)

        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(25, 0, 25, 10)

        self.label = QLabel('将代码文件拖拽到此窗口，或点击"浏览文件"添加')
        self.label.setObjectName("instructionLabel")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content_layout.addWidget(self.label)

        self.listbox = QListWidget()
        content_layout.addWidget(self.listbox)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        self.btn_browse = QPushButton('浏览文件')
        self.btn_browse.setObjectName("browseButton")
        self.btn_browse.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_browse.clicked.connect(self.browse_files)
        btn_layout.addWidget(self.btn_browse)

        self.btn_process = QPushButton('处理并下载/保存到指定位置')
        self.btn_process.setObjectName("processButton")
        self.btn_process.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_process.clicked.connect(self.process_files)
        btn_layout.addWidget(self.btn_process)

        content_layout.addLayout(btn_layout)
        container_layout.addLayout(content_layout)
        
        main_layout.addWidget(self.container)
        self.setLayout(main_layout)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if os.path.isfile(path) and path not in self.files:
                self.files.append(path)
                self.listbox.addItem(path)

    def browse_files(self):
        file_paths, _ = QFileDialog.getOpenFileNames(self, '选择代码文件', '', 'All Files (*)')
        for path in file_paths:
            if path not in self.files:
                self.files.append(path)
                self.listbox.addItem(path)

    def process_files(self):
        if not self.files:
            self.label.setText('请先添加文件。')
            return

        save_dir = QFileDialog.getExistingDirectory(self, '选择处理后文件的保存目录')
        if not save_dir:
            return

        success_count = 0
        for file_path in self.files:
            if self.remove_comments(file_path, save_dir):
                success_count += 1

        self.files.clear()
        self.listbox.clear()
        self.label.setText(f'处理完成，共成功处理 {success_count} 个文件。')

    def remove_comments(self, file_path, save_dir):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            try:
                lexer = get_lexer_for_filename(file_path)
            except Exception:
                lexer = TextLexer()

            tokens = lex(content, lexer)
            processed_content = ""
            
            for token_type, value in tokens:
                if token_type not in Comment:
                    processed_content += value

            filename = os.path.basename(file_path)
            new_path = os.path.join(save_dir, filename)

            with open(new_path, 'w', encoding='utf-8') as f:
                f.write(processed_content)
            
            return True
        except Exception as e:
            print(f"处理文件 {file_path} 时发生错误: {e}")
            return False

def resource_path(relative_path):
    """获取资源的绝对路径，兼容开发环境和 PyInstaller 打包后的临时运行环境"""
    if hasattr(sys, '_MEIPASS'):
        
        return os.path.join(sys._MEIPASS, relative_path)
    
    return os.path.join(os.path.abspath("."), relative_path)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    
    
    style_file = resource_path("style.qss")
    if os.path.exists(style_file):
        with open(style_file, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    else:
        print(f"警告: 未找到样式表文件 {style_file}")

    ex = CommentRemoverApp()
    ex.show()
    sys.exit(app.exec())
