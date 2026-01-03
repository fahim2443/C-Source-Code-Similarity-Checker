"""
C++ Source Code Similarity Checker - Main GUI Application
A professional tool for comparing C++ source code files using hash table-based
keyword analysis and visual diff comparison.

Similar to diffchecker.com with side-by-side comparison and highlighting.
"""

import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QPushButton, QLabel, QFileDialog, QSplitter,
    QFrame, QGroupBox, QTableWidget, QTableWidgetItem,
    QTabWidget, QMessageBox,
    QStatusBar, QMenuBar, QMenu, QAction, QToolBar,
    QGridLayout
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import (
    QFont, QColor, QTextCharFormat, QSyntaxHighlighter,
    QTextDocument, QPalette, QPainter
)

from analyzer import SourceCodeAnalyzer, interpret_similarity
from diff_engine import DiffEngine, DiffType, DiffLine
from hash_table import KeywordHashTable


class CppSyntaxHighlighter(QSyntaxHighlighter):
    """Syntax highlighter for C++ source code."""
    
    def __init__(self, document):
        super().__init__(document)
        self.highlighting_rules = []
        
        # Keywords
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#0000FF"))
        keyword_format.setFontWeight(QFont.Bold)
        
        keywords = KeywordHashTable.CPP_KEYWORDS
        for word in keywords:
            pattern = f"\\b{word}\\b"
            self.highlighting_rules.append((pattern, keyword_format))
        
        # Strings
        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#008000"))
        self.highlighting_rules.append((r'"[^"\\]*(\\.[^"\\]*)*"', string_format))
        self.highlighting_rules.append((r"'[^'\\]*(\\.[^'\\]*)*'", string_format))
        
        # Comments
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#808080"))
        comment_format.setFontItalic(True)
        self.highlighting_rules.append((r'//[^\n]*', comment_format))
        
        # Numbers
        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#FF8C00"))
        self.highlighting_rules.append((r'\b\d+\.?\d*\b', number_format))
        
        # Preprocessor
        preprocessor_format = QTextCharFormat()
        preprocessor_format.setForeground(QColor("#8B008B"))
        self.highlighting_rules.append((r'#\w+', preprocessor_format))
        
        # Functions
        function_format = QTextCharFormat()
        function_format.setForeground(QColor("#795E26"))
        self.highlighting_rules.append((r'\b[A-Za-z_][A-Za-z0-9_]*(?=\s*\()', function_format))
    
    def highlightBlock(self, text):
        import re
        for pattern, fmt in self.highlighting_rules:
            for match in re.finditer(pattern, text):
                start = match.start()
                length = match.end() - start
                self.setFormat(start, length, fmt)


class CodeEditor(QTextEdit):
    """Custom code editor with line numbers and syntax highlighting."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        # Use Monaco for macOS, Consolas for Windows, or monospace as fallback
        font = QFont()
        font.setFamilies(["Monaco", "Menlo", "Consolas", "Courier New", "monospace"])
        font.setPointSize(12)
        font.setStyleHint(QFont.Monospace)
        self.setFont(font)
        self.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                padding: 5px;
            }
        """)
        self.setLineWrapMode(QTextEdit.NoWrap)
        self.highlighter = CppSyntaxHighlighter(self.document())
    
    def setCode(self, code):
        self.setPlainText(code)


class DiffViewer(QWidget):
    """Side-by-side diff viewer with highlighting."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.diff_engine = DiffEngine()
        self.diff_result = []
    
    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Left panel (File 1)
        self.left_panel = QTextEdit()
        self.left_panel.setReadOnly(True)
        font = QFont()
        font.setFamilies(["Monaco", "Menlo", "Consolas", "Courier New", "monospace"])
        font.setPointSize(12)
        font.setStyleHint(QFont.Monospace)
        self.left_panel.setFont(font)
        self.left_panel.setLineWrapMode(QTextEdit.NoWrap)
        
        # Right panel (File 2)
        self.right_panel = QTextEdit()
        self.right_panel.setReadOnly(True)
        self.right_panel.setFont(font)
        self.right_panel.setLineWrapMode(QTextEdit.NoWrap)
        
        # Sync scrolling
        self.left_panel.verticalScrollBar().valueChanged.connect(
            self.right_panel.verticalScrollBar().setValue
        )
        self.right_panel.verticalScrollBar().valueChanged.connect(
            self.left_panel.verticalScrollBar().setValue
        )
        
        self.left_panel.horizontalScrollBar().valueChanged.connect(
            self.right_panel.horizontalScrollBar().setValue
        )
        self.right_panel.horizontalScrollBar().valueChanged.connect(
            self.left_panel.horizontalScrollBar().setValue
        )
        
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(self.left_panel)
        splitter.addWidget(self.right_panel)
        splitter.setSizes([500, 500])
        
        layout.addWidget(splitter)
    
    def set_diff(self, code1: str, code2: str):
        """Compute and display diff between two code snippets. Highlights SAME lines."""
        self.diff_result = self.diff_engine.compute_diff(code1, code2)
        
        left_html = []
        right_html = []
        
        for diff_line in self.diff_result:
            # Left side
            if diff_line.diff_type in [DiffType.EQUAL, DiffType.DELETE, DiffType.REPLACE]:
                line_num = f"{diff_line.line_num1:4d}"
                content = self._escape_html(diff_line.content1)
                if diff_line.diff_type == DiffType.EQUAL:
                    # Highlight SAME lines with green background
                    left_html.append(
                        f'<div style="background-color:#1a3d1a;color:#4CAF50;white-space:pre;font-family:Monaco,Menlo,Consolas,monospace;">'
                        f'<span style="color:#6a9955;margin-right:10px;">{line_num}</span>{content}</div>'
                    )
                else:
                    # Different lines - normal style (not highlighted)
                    left_html.append(
                        f'<div style="background-color:#1e1e1e;color:#d4d4d4;white-space:pre;font-family:Monaco,Menlo,Consolas,monospace;">'
                        f'<span style="color:#6a9955;margin-right:10px;">{line_num}</span>{content}</div>'
                    )
            else:
                left_html.append(
                    f'<div style="background-color:#1e1e1e;color:#6a6a6a;white-space:pre;font-family:Monaco,Menlo,Consolas,monospace;">'
                    f'<span style="margin-right:10px;">    </span></div>'
                )
            
            # Right side
            if diff_line.diff_type in [DiffType.EQUAL, DiffType.INSERT, DiffType.REPLACE]:
                line_num = f"{diff_line.line_num2:4d}"
                content = self._escape_html(diff_line.content2)
                if diff_line.diff_type == DiffType.EQUAL:
                    # Highlight SAME lines with green background
                    right_html.append(
                        f'<div style="background-color:#1a3d1a;color:#4CAF50;white-space:pre;font-family:Monaco,Menlo,Consolas,monospace;">'
                        f'<span style="color:#6a9955;margin-right:10px;">{line_num}</span>{content}</div>'
                    )
                else:
                    # Different lines - normal style (not highlighted)
                    right_html.append(
                        f'<div style="background-color:#1e1e1e;color:#d4d4d4;white-space:pre;font-family:Monaco,Menlo,Consolas,monospace;">'
                        f'<span style="color:#6a9955;margin-right:10px;">{line_num}</span>{content}</div>'
                    )
            else:
                right_html.append(
                    f'<div style="background-color:#1e1e1e;color:#6a6a6a;white-space:pre;font-family:Monaco,Menlo,Consolas,monospace;">'
                    f'<span style="margin-right:10px;">    </span></div>'
                )
        
        self.left_panel.setHtml(
            f'<div style="background-color:#1e1e1e;padding:5px;">{"".join(left_html)}</div>'
        )
        self.right_panel.setHtml(
            f'<div style="background-color:#1e1e1e;padding:5px;">{"".join(right_html)}</div>'
        )
        
        # Apply dark theme
        dark_style = """
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
            }
        """
        self.left_panel.setStyleSheet(dark_style)
        self.right_panel.setStyleSheet(dark_style)
    
    def _escape_html(self, text):
        """Escape HTML special characters."""
        return (text.replace("&", "&amp;")
                   .replace("<", "&lt;")
                   .replace(">", "&gt;")
                   .replace(" ", "&nbsp;")
                   .replace("\t", "&nbsp;&nbsp;&nbsp;&nbsp;"))
    
    def get_stats(self):
        """Get diff statistics."""
        return self.diff_engine.get_diff_stats(self.diff_result)


class SimilarityGauge(QWidget):
    """Custom widget to display similarity as a gauge/meter."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.value = 0
        self.setMinimumSize(200, 200)
    
    def setValue(self, value):
        self.value = max(0, min(100, value))
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw background
        painter.fillRect(self.rect(), QColor("#1e1e1e"))
        
        # Calculate center and radius
        center_x = self.width() // 2
        center_y = self.height() // 2
        radius = min(center_x, center_y) - 20
        
        # Draw outer circle
        painter.setPen(QColor("#3c3c3c"))
        painter.setBrush(QColor("#2d2d2d"))
        painter.drawEllipse(center_x - radius, center_y - radius, 
                           radius * 2, radius * 2)
        
        # Draw progress arc
        from PyQt5.QtCore import QRectF
        from PyQt5.QtGui import QPen
        
        pen = QPen()
        pen.setWidth(15)
        
        # Color based on similarity
        if self.value >= 80:
            color = QColor("#4CAF50")  # Green
        elif self.value >= 60:
            color = QColor("#8BC34A")  # Light Green
        elif self.value >= 40:
            color = QColor("#FFC107")  # Yellow
        elif self.value >= 20:
            color = QColor("#FF9800")  # Orange
        else:
            color = QColor("#F44336")  # Red
        
        pen.setColor(color)
        painter.setPen(pen)
        
        rect = QRectF(center_x - radius + 10, center_y - radius + 10,
                     (radius - 10) * 2, (radius - 10) * 2)
        
        # Draw arc (angle is in 1/16th of a degree, starting from 3 o'clock)
        start_angle = 90 * 16  # Start from top
        span_angle = -int(self.value * 3.6 * 16)  # Negative for clockwise
        painter.drawArc(rect, start_angle, span_angle)
        
        # Draw value text
        painter.setPen(QColor("#ffffff"))
        font = QFont("Arial", 24, QFont.Bold)
        painter.setFont(font)
        text = f"{self.value:.1f}%"
        text_rect = painter.fontMetrics().boundingRect(text)
        painter.drawText(center_x - text_rect.width() // 2,
                        center_y + text_rect.height() // 4, text)
        
        # Draw label
        font = QFont("Arial", 10)
        painter.setFont(font)
        painter.setPen(QColor("#888888"))
        label = "Similarity"
        label_rect = painter.fontMetrics().boundingRect(label)
        painter.drawText(center_x - label_rect.width() // 2,
                        center_y + 35, label)


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.analyzer = SourceCodeAnalyzer()
        self.code1 = ""
        self.code2 = ""
        self.file1_path = ""
        self.file2_path = ""
        self.init_ui()
        self.load_default_samples()
    
    def load_default_samples(self):
        """Load default sample files on startup."""
        import os
        base_path = os.path.dirname(os.path.abspath(__file__))
        sample1 = os.path.join(base_path, "test_samples", "sample1_bubble_sort.cpp")
        sample2 = os.path.join(base_path, "test_samples", "sample2_similar_sort.cpp")
        
        try:
            if os.path.exists(sample1):
                with open(sample1, 'r', encoding='utf-8') as f:
                    self.code1 = f.read()
                self.file1_path = sample1
                self.code_editor1.setPlainText(self.code1)
                self.file1_label.setText(os.path.basename(sample1))
                self.file1_label.setStyleSheet("color: #4CAF50;")
            
            if os.path.exists(sample2):
                with open(sample2, 'r', encoding='utf-8') as f:
                    self.code2 = f.read()
                self.file2_path = sample2
                self.code_editor2.setPlainText(self.code2)
                self.file2_label.setText(os.path.basename(sample2))
                self.file2_label.setStyleSheet("color: #4CAF50;")
            
            self.update_quick_stats()
        except Exception:
            pass  # Silently fail if samples don't exist
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("C++ Source Code Similarity Checker")
        self.setMinimumSize(1400, 900)
        self.setStyleSheet(self._get_main_stylesheet())
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # Create menu bar
        self._create_menu_bar()
        
        # Create toolbar
        self._create_toolbar()
        
        # Header
        header = self._create_header()
        main_layout.addWidget(header)
        
        # Main content with tabs
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                background-color: #252526;
            }
            QTabBar::tab {
                background-color: #2d2d2d;
                color: #d4d4d4;
                padding: 10px 20px;
                border: 1px solid #3c3c3c;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background-color: #1e1e1e;
                border-bottom: 2px solid #0078d4;
            }
            QTabBar::tab:hover {
                background-color: #3c3c3c;
            }
        """)
        
        # Tab 1: Input
        input_tab = self._create_input_tab()
        self.tabs.addTab(input_tab, "📁 Input Files")
        
        # Tab 2: Diff View
        self.diff_tab = self._create_diff_tab()
        self.tabs.addTab(self.diff_tab, "🔍 Comparison View")
        
        # Tab 3: Analysis
        self.analysis_tab = self._create_analysis_tab()
        self.tabs.addTab(self.analysis_tab, "📊 Analysis Results")
        
        main_layout.addWidget(self.tabs)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background-color: #007ACC;
                color: white;
                padding: 5px;
            }
        """)
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready - Load two C++ source files to begin comparison")
    
    def _get_main_stylesheet(self):
        """Get the main application stylesheet."""
        return """
            QMainWindow {
                background-color: #1e1e1e;
            }
            QWidget {
                background-color: #1e1e1e;
                color: #d4d4d4;
            }
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #1084d8;
            }
            QPushButton:pressed {
                background-color: #006cbd;
            }
            QPushButton:disabled {
                background-color: #3c3c3c;
                color: #6a6a6a;
            }
            QLabel {
                color: #d4d4d4;
            }
            QGroupBox {
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #d4d4d4;
            }
            QTableWidget {
                background-color: #252526;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                gridline-color: #3c3c3c;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QHeaderView::section {
                background-color: #2d2d2d;
                color: #d4d4d4;
                padding: 8px;
                border: 1px solid #3c3c3c;
                font-weight: bold;
            }
            QScrollBar:vertical {
                background-color: #2d2d2d;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #5a5a5a;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #6a6a6a;
            }
            QScrollBar:horizontal {
                background-color: #2d2d2d;
                height: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:horizontal {
                background-color: #5a5a5a;
                border-radius: 6px;
                min-width: 20px;
            }
            QCheckBox {
                color: #d4d4d4;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 3px;
                border: 1px solid #5a5a5a;
                background-color: #2d2d2d;
            }
            QCheckBox::indicator:checked {
                background-color: #0078d4;
                border-color: #0078d4;
            }
        """
    
    def _create_menu_bar(self):
        """Create the menu bar."""
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background-color: #2d2d2d;
                color: #d4d4d4;
                padding: 5px;
            }
            QMenuBar::item:selected {
                background-color: #3c3c3c;
            }
            QMenu {
                background-color: #2d2d2d;
                color: #d4d4d4;
                border: 1px solid #3c3c3c;
            }
            QMenu::item:selected {
                background-color: #0078d4;
            }
        """)
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        open_file1_action = QAction("Open File 1...", self)
        open_file1_action.setShortcut("Ctrl+1")
        open_file1_action.triggered.connect(lambda: self.load_file(1))
        file_menu.addAction(open_file1_action)
        
        open_file2_action = QAction("Open File 2...", self)
        open_file2_action.setShortcut("Ctrl+2")
        open_file2_action.triggered.connect(lambda: self.load_file(2))
        file_menu.addAction(open_file2_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def _create_toolbar(self):
        """Create the toolbar."""
        toolbar = QToolBar()
        toolbar.setStyleSheet("""
            QToolBar {
                background-color: #2d2d2d;
                border: none;
                spacing: 10px;
                padding: 5px;
            }
            QToolButton {
                background-color: transparent;
                color: #d4d4d4;
                padding: 8px 15px;
                border-radius: 4px;
            }
            QToolButton:hover {
                background-color: #3c3c3c;
            }
        """)
        self.addToolBar(toolbar)
        
        # Add toolbar actions
        load1_action = toolbar.addAction("📂 Load File 1")
        load1_action.triggered.connect(lambda: self.load_file(1))
        
        load2_action = toolbar.addAction("📂 Load File 2")
        load2_action.triggered.connect(lambda: self.load_file(2))
        
        toolbar.addSeparator()
        
        compare_action = toolbar.addAction("⚡ Compare")
        compare_action.triggered.connect(self.compare_files)
        
        toolbar.addSeparator()
        
        clear_action = toolbar.addAction("🗑️ Clear All")
        clear_action.triggered.connect(self.clear_all)
    
    def _create_header(self):
        """Create the header section."""
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: #252526;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        
        layout = QHBoxLayout(header)
        
        # Title
        title_layout = QVBoxLayout()
        title = QLabel("🔍 C++ Source Code Similarity Checker")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #0078d4;")
        subtitle = QLabel("Compare C++ programs using hash table-based keyword analysis")
        subtitle.setStyleSheet("font-size: 12px; color: #888888;")
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        
        layout.addLayout(title_layout)
        layout.addStretch()
        
        # Quick stats
        self.quick_stats = QLabel("No files loaded")
        self.quick_stats.setStyleSheet("""
            font-size: 14px;
            color: #888888;
            padding: 10px;
            background-color: #1e1e1e;
            border-radius: 4px;
        """)
        layout.addWidget(self.quick_stats)
        
        return header
    
    def _create_input_tab(self):
        """Create the input files tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # File inputs in a horizontal layout
        files_layout = QHBoxLayout()
        
        # File 1 section
        file1_group = QGroupBox("📄 Source Code 1")
        file1_layout = QVBoxLayout(file1_group)
        
        file1_header = QHBoxLayout()
        self.file1_label = QLabel("No file loaded")
        self.file1_label.setStyleSheet("color: #888888;")
        load_btn1 = QPushButton("Load File")
        load_btn1.setMaximumWidth(100)
        load_btn1.clicked.connect(lambda: self.load_file(1))
        file1_header.addWidget(self.file1_label)
        file1_header.addStretch()
        file1_header.addWidget(load_btn1)
        file1_layout.addLayout(file1_header)
        
        self.code_editor1 = CodeEditor()
        self.code_editor1.setPlaceholderText("Paste C++ code here or load a file...")
        self.code_editor1.textChanged.connect(self.on_code1_changed)
        file1_layout.addWidget(self.code_editor1)
        
        files_layout.addWidget(file1_group)
        
        # File 2 section
        file2_group = QGroupBox("📄 Source Code 2")
        file2_layout = QVBoxLayout(file2_group)
        
        file2_header = QHBoxLayout()
        self.file2_label = QLabel("No file loaded")
        self.file2_label.setStyleSheet("color: #888888;")
        load_btn2 = QPushButton("Load File")
        load_btn2.setMaximumWidth(100)
        load_btn2.clicked.connect(lambda: self.load_file(2))
        file2_header.addWidget(self.file2_label)
        file2_header.addStretch()
        file2_header.addWidget(load_btn2)
        file2_layout.addLayout(file2_header)
        
        self.code_editor2 = CodeEditor()
        self.code_editor2.setPlaceholderText("Paste C++ code here or load a file...")
        self.code_editor2.textChanged.connect(self.on_code2_changed)
        file2_layout.addWidget(self.code_editor2)
        
        files_layout.addWidget(file2_group)
        
        layout.addLayout(files_layout)
        
        # Compare button
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.compare_btn = QPushButton("⚡ Compare Source Codes")
        self.compare_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                padding: 15px 40px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.compare_btn.clicked.connect(self.compare_files)
        button_layout.addWidget(self.compare_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        return widget
    
    def _create_diff_tab(self):
        """Create the diff comparison tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(5)
        
        # Compact header with file names
        header_layout = QHBoxLayout()
        header_layout.setSpacing(10)
        
        self.diff_file1_label = QLabel("File 1")
        self.diff_file1_label.setStyleSheet("""
            font-weight: bold;
            font-size: 12px;
            padding: 5px 10px;
            background-color: #2d2d2d;
            border-radius: 4px;
        """)
        header_layout.addWidget(self.diff_file1_label)
        
        self.diff_file2_label = QLabel("File 2")
        self.diff_file2_label.setStyleSheet("""
            font-weight: bold;
            font-size: 12px;
            padding: 5px 10px;
            background-color: #2d2d2d;
            border-radius: 4px;
        """)
        header_layout.addWidget(self.diff_file2_label)
        
        # Legend - only show "Same" highlight indicator
        header_layout.addStretch()
        
        legend_label = QLabel("🟢 Highlighted = Same lines")
        legend_label.setStyleSheet("font-size: 11px; padding: 2px 10px; color: #4CAF50;")
        header_layout.addWidget(legend_label)
        
        layout.addLayout(header_layout)
        
        # Diff viewer - takes most space
        self.diff_viewer = DiffViewer()
        layout.addWidget(self.diff_viewer, 1)  # stretch factor 1 to take remaining space
        
        # Stats bar (compact)
        self.diff_stats_label = QLabel("No comparison performed yet")
        self.diff_stats_label.setStyleSheet("""
            padding: 5px 10px;
            background-color: #2d2d2d;
            border-radius: 4px;
            font-size: 11px;
        """)
        layout.addWidget(self.diff_stats_label)
        
        return widget
    
    def _create_analysis_tab(self):
        """Create the analysis results tab."""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        
        # Left panel - Similarity gauge and summary
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        # Similarity gauge
        gauge_group = QGroupBox("Overall Similarity")
        gauge_layout = QVBoxLayout(gauge_group)
        self.similarity_gauge = SimilarityGauge()
        gauge_layout.addWidget(self.similarity_gauge, alignment=Qt.AlignCenter)
        
        self.similarity_interpretation = QLabel("Load files and compare")
        self.similarity_interpretation.setStyleSheet("""
            font-size: 14px;
            color: #888888;
            padding: 10px;
            text-align: center;
        """)
        self.similarity_interpretation.setAlignment(Qt.AlignCenter)
        gauge_layout.addWidget(self.similarity_interpretation)
        
        left_layout.addWidget(gauge_group)
        
        # Distance metrics (only keyword-based as per requirements)
        metrics_group = QGroupBox("📏 Distance Metrics")
        metrics_layout = QGridLayout(metrics_group)
        
        self.kw_distance_label = QLabel("0.00")
        self.kw_cosine_label = QLabel("0.00")
        
        metrics_layout.addWidget(QLabel("Distance (s):"), 0, 0)
        metrics_layout.addWidget(self.kw_distance_label, 0, 1)
        metrics_layout.addWidget(QLabel("Cosine Similarity:"), 1, 0)
        metrics_layout.addWidget(self.kw_cosine_label, 1, 1)
        
        left_layout.addWidget(metrics_group)
        left_layout.addStretch()
        
        left_panel.setMaximumWidth(350)
        layout.addWidget(left_panel)
        
        # Right panel - Tables
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Keyword frequency table
        kw_group = QGroupBox("🔑 Keyword Frequency Comparison")
        kw_layout = QVBoxLayout(kw_group)
        
        self.keyword_table = QTableWidget()
        self.keyword_table.setColumnCount(4)
        self.keyword_table.setHorizontalHeaderLabels(
            ["Keyword", "File 1 Count", "File 2 Count", "Difference"]
        )
        self.keyword_table.horizontalHeader().setStretchLastSection(True)
        self.keyword_table.setAlternatingRowColors(True)
        self.keyword_table.setStyleSheet("""
            QTableWidget {
                alternate-background-color: #2a2a2a;
            }
        """)
        kw_layout.addWidget(self.keyword_table)
        
        right_layout.addWidget(kw_group)
        
        # Vector display
        vector_group = QGroupBox("📊 Frequency Vectors")
        vector_layout = QVBoxLayout(vector_group)
        
        self.vector1_label = QLabel("X1 = []")
        self.vector1_label.setStyleSheet("font-family: Monaco, Menlo, Consolas, monospace; padding: 5px; background-color: #2d2d2d; border-radius: 4px;")
        self.vector1_label.setWordWrap(True)
        vector_layout.addWidget(self.vector1_label)
        
        self.vector2_label = QLabel("X2 = []")
        self.vector2_label.setStyleSheet("font-family: Monaco, Menlo, Consolas, monospace; padding: 5px; background-color: #2d2d2d; border-radius: 4px;")
        self.vector2_label.setWordWrap(True)
        vector_layout.addWidget(self.vector2_label)
        
        right_layout.addWidget(vector_group)
        
        layout.addWidget(right_panel)
        
        return widget
    
    def load_file(self, file_num):
        """Load a source code file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            f"Select Source Code File {file_num}",
            "",
            "C++ Files (*.cpp *.cc *.cxx *.c++ *.h *.hpp *.hxx);;All Files (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                    code = f.read()
                
                if file_num == 1:
                    self.code1 = code
                    self.file1_path = file_path
                    self.code_editor1.setPlainText(code)
                    self.file1_label.setText(os.path.basename(file_path))
                    self.file1_label.setStyleSheet("color: #4CAF50;")
                else:
                    self.code2 = code
                    self.file2_path = file_path
                    self.code_editor2.setPlainText(code)
                    self.file2_label.setText(os.path.basename(file_path))
                    self.file2_label.setStyleSheet("color: #4CAF50;")
                
                self.update_quick_stats()
                self.status_bar.showMessage(f"Loaded: {file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load file: {str(e)}")
    
    def on_code1_changed(self):
        """Handle code 1 text change."""
        self.code1 = self.code_editor1.toPlainText()
        self.update_quick_stats()
    
    def on_code2_changed(self):
        """Handle code 2 text change."""
        self.code2 = self.code_editor2.toPlainText()
        self.update_quick_stats()
    
    def update_quick_stats(self):
        """Update the quick stats display."""
        lines1 = len(self.code1.splitlines()) if self.code1 else 0
        lines2 = len(self.code2.splitlines()) if self.code2 else 0
        
        if lines1 > 0 and lines2 > 0:
            self.quick_stats.setText(f"File 1: {lines1} lines | File 2: {lines2} lines")
            self.quick_stats.setStyleSheet("""
                font-size: 14px;
                color: #4CAF50;
                padding: 10px;
                background-color: #1e1e1e;
                border-radius: 4px;
            """)
        elif lines1 > 0 or lines2 > 0:
            self.quick_stats.setText(f"File 1: {lines1} lines | File 2: {lines2} lines")
            self.quick_stats.setStyleSheet("""
                font-size: 14px;
                color: #FFC107;
                padding: 10px;
                background-color: #1e1e1e;
                border-radius: 4px;
            """)
        else:
            self.quick_stats.setText("No files loaded")
            self.quick_stats.setStyleSheet("""
                font-size: 14px;
                color: #888888;
                padding: 10px;
                background-color: #1e1e1e;
                border-radius: 4px;
            """)
    
    def compare_files(self):
        """Compare the two source codes."""
        if not self.code1 or not self.code2:
            QMessageBox.warning(
                self, 
                "Missing Input", 
                "Please load or paste both source code files before comparing."
            )
            return
        
        self.status_bar.showMessage("Analyzing source codes...")
        QApplication.processEvents()
        
        try:
            # Perform analysis using core keywords (as per teacher's requirements)
            result = self.analyzer.analyze_similarity(
                self.code1,
                self.code2,
                use_all_keywords=False,  # Use only core 10 keywords
                include_identifiers=False,  # Basic requirement only
                identifier_weight=0.3
            )
            
            # Update diff view
            self.diff_file1_label.setText(
                os.path.basename(self.file1_path) if self.file1_path else "File 1"
            )
            self.diff_file2_label.setText(
                os.path.basename(self.file2_path) if self.file2_path else "File 2"
            )
            self.diff_viewer.set_diff(self.code1, self.code2)
            
            # Update diff stats
            diff_stats = self.diff_viewer.get_stats()
            self.diff_stats_label.setText(
                f"Lines: {diff_stats['total_lines']} total | "
                f"✓ {diff_stats['equal_lines']} same | "
                f"+ {diff_stats['inserted_lines']} added | "
                f"- {diff_stats['deleted_lines']} removed | "
                f"≠ {diff_stats['replaced_lines']} changed | "
                f"Line Similarity: {diff_stats['similarity_percentage']:.1f}%"
            )
            
            # Update similarity gauge
            self.similarity_gauge.setValue(result['combined_similarity'])
            self.similarity_interpretation.setText(
                interpret_similarity(result['combined_similarity'])
            )
            
            # Update metrics
            self.kw_distance_label.setText(f"{result['keyword_distance']:.4f}")
            self.kw_cosine_label.setText(f"{result['keyword_cosine_similarity']:.4f}")
            
            # Update vectors display
            keywords = result['keywords']
            v1 = result['keyword_vector1']
            v2 = result['keyword_vector2']
            
            self.vector1_label.setText(f"X1 = {v1}")
            self.vector2_label.setText(f"X2 = {v2}")
            
            # Update keyword table with center-aligned values
            self.keyword_table.setRowCount(len(keywords))
            for i, kw in enumerate(keywords):
                count1 = v1[i]
                count2 = v2[i]
                diff = abs(count1 - count2)
                
                # Keyword column (left aligned)
                kw_item = QTableWidgetItem(kw)
                self.keyword_table.setItem(i, 0, kw_item)
                
                # Count columns (center aligned)
                count1_item = QTableWidgetItem(str(count1))
                count1_item.setTextAlignment(Qt.AlignCenter)
                self.keyword_table.setItem(i, 1, count1_item)
                
                count2_item = QTableWidgetItem(str(count2))
                count2_item.setTextAlignment(Qt.AlignCenter)
                self.keyword_table.setItem(i, 2, count2_item)
                
                # Difference column (center aligned with color)
                diff_item = QTableWidgetItem(str(diff))
                diff_item.setTextAlignment(Qt.AlignCenter)
                if diff > 0:
                    diff_item.setForeground(QColor("#ff6b6b"))
                else:
                    diff_item.setForeground(QColor("#4CAF50"))
                self.keyword_table.setItem(i, 3, diff_item)
            
            self.keyword_table.resizeColumnsToContents()
            
            # Switch to comparison view tab
            self.tabs.setCurrentIndex(1)
            
            self.status_bar.showMessage(
                f"Comparison complete! Similarity: {result['keyword_similarity_percentage']:.2f}% | "
                f"Distance (s): {result['keyword_distance']:.4f}"
            )
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Analysis failed: {str(e)}")
            self.status_bar.showMessage("Analysis failed!")
    
    def clear_all(self):
        """Clear all inputs and results."""
        self.code1 = ""
        self.code2 = ""
        self.file1_path = ""
        self.file2_path = ""
        
        self.code_editor1.clear()
        self.code_editor2.clear()
        
        self.file1_label.setText("No file loaded")
        self.file1_label.setStyleSheet("color: #888888;")
        self.file2_label.setText("No file loaded")
        self.file2_label.setStyleSheet("color: #888888;")
        
        self.similarity_gauge.setValue(0)
        self.similarity_interpretation.setText("Load files and compare")
        
        self.keyword_table.setRowCount(0)
        
        self.vector1_label.setText("X1 = []")
        self.vector2_label.setText("X2 = []")
        
        self.update_quick_stats()
        self.status_bar.showMessage("Cleared all data")
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About C++ Similarity Checker",
            """<h2>C++ Source Code Similarity Checker</h2>
            <p>Version 1.0</p>
            <p>A professional tool for comparing C++ source code files using 
            hash table-based keyword analysis and visual diff comparison.</p>
            <p><b>Features:</b></p>
            <ul>
                <li>Hash table implementation for keyword storage</li>
                <li>Euclidean distance calculation for similarity</li>
                <li>User identifier analysis (advanced)</li>
                <li>Side-by-side visual diff comparison</li>
                <li>Syntax highlighting</li>
            </ul>
            <p>Course Design Project</p>
            """
        )


def main():
    """Main entry point."""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Set dark palette
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(30, 30, 30))
    palette.setColor(QPalette.WindowText, QColor(212, 212, 212))
    palette.setColor(QPalette.Base, QColor(37, 37, 38))
    palette.setColor(QPalette.AlternateBase, QColor(45, 45, 45))
    palette.setColor(QPalette.ToolTipBase, QColor(212, 212, 212))
    palette.setColor(QPalette.ToolTipText, QColor(212, 212, 212))
    palette.setColor(QPalette.Text, QColor(212, 212, 212))
    palette.setColor(QPalette.Button, QColor(45, 45, 45))
    palette.setColor(QPalette.ButtonText, QColor(212, 212, 212))
    palette.setColor(QPalette.BrightText, Qt.red)
    palette.setColor(QPalette.Link, QColor(0, 120, 212))
    palette.setColor(QPalette.Highlight, QColor(0, 120, 212))
    palette.setColor(QPalette.HighlightedText, Qt.white)
    app.setPalette(palette)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
