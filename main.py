import sys
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QFileDialog, QMessageBox,
    QVBoxLayout, QWidget, QPushButton, QHBoxLayout,
    QTextBrowser, QSplitter
)
from editor.code_editor import CodeEditor
from analyzer.error_checker import analyze_code
from editor.highlighter import ErrorHighlighter


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("C/C++ Error Detection and Recovery IDE")
        self.setGeometry(100, 100, 1000, 700)

        # Editor and highlighter setup
        self.editor = CodeEditor()
        self.highlighter = ErrorHighlighter(self.editor.document())
        self.current_file = None

        # Console setup
        self.console = QTextBrowser()
        self.console.setOpenExternalLinks(False)
        self.console.setReadOnly(True)
        self.console.setStyleSheet("background-color: #1e1e1e; color: #f8f8f2; font-family: Consolas;")
        self.console.setFixedHeight(200)
        self.console.anchorClicked.connect(self.on_console_link_clicked)

        layout = QVBoxLayout()
        layout.addLayout(self._create_buttons())

        # Splitter for resizable editor and console
        splitter = QSplitter()
        splitter.setOrientation(Qt.Vertical)  # Corrected orientation to Qt.Vertical
        splitter.addWidget(self.editor)
        splitter.addWidget(self.console)

        layout.addWidget(splitter)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def _create_buttons(self):
        button_layout = QHBoxLayout()

        open_btn = QPushButton("📂 Open File")
        save_btn = QPushButton("💾 Save File")
        run_btn = QPushButton("▶️ Run Analysis")
        fix_btn = QPushButton("🛠️ Auto-Fix")

        open_btn.clicked.connect(self.open_file)
        save_btn.clicked.connect(self.save_file)
        run_btn.clicked.connect(self.run_analysis)
        fix_btn.clicked.connect(self.auto_fix)

        for btn in [open_btn, save_btn, run_btn, fix_btn]:
            button_layout.addWidget(btn)

        return button_layout

    def open_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Open C/C++ File", "", "C/C++ Files (*.c *.cpp)")
        if file_name:
            with open(file_name, "r") as file:
                self.editor.setPlainText(file.read())
            self.current_file = file_name

    def save_file(self):
        if self.current_file:
            with open(self.current_file, "w") as file:
                file.write(self.editor.toPlainText())
            QMessageBox.information(self, "File Saved", f"File saved successfully as {self.current_file}")
        else:
            file_name, _ = QFileDialog.getSaveFileName(self, "Save File", "", "C/C++ Files (*.c *.cpp)")
            if file_name:
                with open(file_name, "w") as file:
                    file.write(self.editor.toPlainText())
                self.current_file = file_name
                QMessageBox.information(self, "File Saved", f"File saved successfully as {file_name}")

    def on_console_link_clicked(self, link):
        if link.startswith("jump_to_line:"):
            line_number = int(link.split(":")[1])
            cursor = self.editor.textCursor()
            cursor.setPosition(self.editor.document().findBlockByNumber(line_number - 1).position())
            self.editor.setTextCursor(cursor)
            self.editor.ensureCursorVisible()

    def run_analysis(self):
        code = self.editor.toPlainText()
        errors = analyze_code(code)

        self.console.clear()

        if not errors:
            self.console.append("✅ No errors found.")
            self.highlighter.set_error_lines([])
        else:
            error_lines = []
            for err in errors:
                sev = ["Ignored", "Note", "Warning", "Error", "Fatal"][err['severity']]
                error_message = f"[{sev}] Line {err['line']}, Col {err['col']}:\n{err['message']}\n"
                link = f'<a href="jump_to_line:{err["line"]}">{error_message}</a>'
                self.console.append(link)
                error_lines.append(err["line"])
            self.highlighter.set_error_lines(error_lines)

    def auto_fix(self):
        code = self.editor.toPlainText()
    
        # Example: Add missing semicolons (a very simple approach for demonstration)
        fixed_code = self.add_missing_semicolons(code)
    
        # Update the editor with the fixed code
        self.editor.setPlainText(fixed_code)
    
        # Show message box to indicate that the code was "auto-fixed"
        QMessageBox.information(self, "Auto-Fix", "Auto-fix logic applied!")

    def add_missing_semicolons(self, code):
        # This is a simple approach where we try to add semicolons at the end of lines that should have them
        lines = code.splitlines()
        fixed_lines = []
    
        for line in lines:
            stripped_line = line.strip()
        
            # Skip lines that are #include, #define, or other lines that shouldn't have semicolons
            if stripped_line.startswith("#include") or stripped_line.startswith("#define") or stripped_line.startswith("#"):
                fixed_lines.append(line)
            # We add a semicolon to lines that seem like they need one
            elif stripped_line and not stripped_line.endswith((';', '{', '}')) and not stripped_line.startswith("//"):
                fixed_lines.append(f"{line};")  # Add semicolon at the end
            else:
                fixed_lines.append(line)
    
        return "\n".join(fixed_lines)



if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
