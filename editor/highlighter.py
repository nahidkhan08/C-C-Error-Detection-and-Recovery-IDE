from PyQt5.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor
from PyQt5.QtCore import Qt, QRegExp

class ErrorHighlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        self.error_lines = []

    def set_error_lines(self, lines):
        self.error_lines = lines
        self.rehighlight()

    def highlightBlock(self, text):
        if self.currentBlock().blockNumber() + 1 in self.error_lines:
            error_format = QTextCharFormat()
            error_format.setUnderlineColor(Qt.red)
            error_format.setUnderlineStyle(QTextCharFormat.SingleUnderline)
            error_format.setBackground(QColor(255, 220, 220))  # light red
            self.setFormat(0, len(text), error_format)
