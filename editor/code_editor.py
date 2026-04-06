from PyQt5.QtWidgets import QPlainTextEdit, QWidget, QTextEdit, QVBoxLayout, QTextBrowser
from PyQt5.QtGui import QPainter, QColor, QTextFormat, QFont, QSyntaxHighlighter, QTextCharFormat
from PyQt5.QtCore import Qt, QRect, QRegExp, QSize  # Added QSize import

# --------- Syntax Highlighter ---------
class CppHighlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(Qt.blue)
        keyword_format.setFontWeight(QFont.Bold)

        keywords = [
            "int", "float", "return", "if", "else", "while", "for", "void", "char", "include",
            "define", "struct", "class", "public", "private", "protected", "new", "delete", "const",
            "static", "switch", "case", "break", "continue", "do", "try", "catch", "namespace"
        ]

        self.highlighting_rules = [
            (QRegExp(r'\b' + kw + r'\b'), keyword_format) for kw in keywords
        ]

        # String literal format
        string_format = QTextCharFormat()
        string_format.setForeground(Qt.darkGreen)
        self.highlighting_rules.append((QRegExp(r'"[^"]*"'), string_format))

        # Comment format
        comment_format = QTextCharFormat()
        comment_format.setForeground(Qt.darkGray)
        comment_format.setFontItalic(True)
        self.highlighting_rules.append((QRegExp(r'//[^\n]*'), comment_format))
        self.highlighting_rules.append((QRegExp(r'/\*.*\*/'), comment_format))

    def highlightBlock(self, text):
        for pattern, fmt in self.highlighting_rules:
            expression = QRegExp(pattern)
            index = expression.indexIn(text)
            while index >= 0:
                length = expression.matchedLength()
                self.setFormat(index, length, fmt)
                index = expression.indexIn(text, index + length)

# --------- Line Number Area ---------
class LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.code_editor = editor

    def sizeHint(self):
        return self.code_editor.line_number_area_size()

    def paintEvent(self, event):
        self.code_editor.line_number_area_paint_event(event)

# --------- Code Editor with Line Numbers ---------
class CodeEditor(QPlainTextEdit):
    def __init__(self):
        super().__init__()
        self.setFont(QFont("Courier", 11))
        self.line_number_area = LineNumberArea(self)

        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.highlight_current_line)

        self.update_line_number_area_width(0)
        self.highlighter = CppHighlighter(self.document())

    def line_number_area_size(self):
        digits = len(str(max(1, self.blockCount())))
        return QSize(12 + self.fontMetrics().horizontalAdvance('9') * digits, 0)

    def update_line_number_area_width(self, _):
        self.setViewportMargins(self.line_number_area_size().width(), 0, 0, 0)

    def update_line_number_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.line_number_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_size().width(), cr.height()))

    def line_number_area_paint_event(self, event):
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), Qt.lightGray)

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = self.blockBoundingGeometry(block).translated(self.contentOffset()).top()
        bottom = top + self.blockBoundingRect(block).height()

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                painter.setPen(Qt.black)
                painter.drawText(0, int(top), self.line_number_area.width() - 4, int(self.fontMetrics().height()),
                                 Qt.AlignRight, number)
            block = block.next()
            top = bottom
            bottom = top + self.blockBoundingRect(block).height()
            block_number += 1

    def highlight_current_line(self):
        extra_selections = []

        if not self.isReadOnly():
            selection = QTextEdit.ExtraSelection()
            selection.format.setBackground(QColor(240, 240, 240))
            selection.format.setProperty(QTextFormat.FullWidthSelection, True)
            selection.cursor = self.textCursor()
            selection.cursor.clearSelection()
            extra_selections.append(selection)

        self.setExtraSelections(extra_selections)
