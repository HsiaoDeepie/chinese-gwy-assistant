# coding: utf-8
"""
身份证号核验组件
依据国家标准 GB 11643-1999《公民身份号码》进行验证
"""

from typing import List

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QWidget

from qfluentwidgets import (
    FluentIcon,
    PlainTextEdit,
    PushButton,
    SubtitleLabel,
    setFont,
    TableWidget,
    HyperlinkButton,
    InfoBar,
    InfoBarPosition,
    SingleDirectionScrollArea,
)

from utils.id_card_validator import IDCardValidator, IDCardInfo


# Constants for UI configuration
class UIConstants:
    """UI configuration constants"""

    TITLE_FONT_SIZE = 24
    SUBTITLE_FONT_SIZE = 14
    BUTTON_FONT_SIZE = 14

    LAYOUT_MARGINS = (40, 30, 40, 20)
    LAYOUT_SPACING = 15
    BUTTON_SPACING = 10

    INPUT_HEIGHT = 150
    TABLE_MIN_HEIGHT = 300


class IDCardWidget(QFrame):
    """身份证号核验组件"""

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setObjectName("IDCard")
        self.initUI()

    def initUI(self):
        """Initialize the user interface"""
        # Main layout
        self.globalLayout = QVBoxLayout(self)

        # Create scroll area using qfluentwidgets' SingleDirectionScrollArea
        self.scrollArea = SingleDirectionScrollArea(orient=Qt.Orientation.Vertical)
        self.scrollArea.setWidgetResizable(True)

        # Create scroll content widget
        self.scrollContent = QWidget()
        self.scrollLayout = QVBoxLayout(self.scrollContent)

        # Set margins for the content, not for the scroll area
        self.scrollLayout.setContentsMargins(*UIConstants.LAYOUT_MARGINS)
        self.scrollLayout.setSpacing(UIConstants.LAYOUT_SPACING)

        # Title section
        self.titleLabel = SubtitleLabel(self.tr("身份证号核验"))
        setFont(self.titleLabel, UIConstants.TITLE_FONT_SIZE)

        # Subtitle
        self.subtitleLabel = SubtitleLabel(self.tr("依据国家标准 GB 11643-1999《公民身份号码》进行验证"))
        setFont(self.subtitleLabel, UIConstants.SUBTITLE_FONT_SIZE)

        # Input area
        self.inputLabel = SubtitleLabel(self.tr("请输入身份证号（每行一个）："))
        setFont(self.inputLabel, UIConstants.SUBTITLE_FONT_SIZE)

        self.textEdit = PlainTextEdit()
        self.textEdit.setPlaceholderText(self.tr("请输入身份证号，每行一个..."))
        self.textEdit.setMinimumHeight(UIConstants.INPUT_HEIGHT)

        # Button area
        self.buttonLayout = QHBoxLayout()
        self.buttonLayout.setSpacing(UIConstants.BUTTON_SPACING)

        self.verifyButton = PushButton(FluentIcon.ACCEPT, self.tr("核验"))
        self.verifyButton.clicked.connect(self.verifyIDCards)

        self.generateButton = PushButton(FluentIcon.ADD, self.tr("随机生成"))
        self.generateButton.clicked.connect(self.generateIDCards)

        self.buttonLayout.addWidget(self.verifyButton)
        self.buttonLayout.addWidget(self.generateButton)
        self.buttonLayout.addStretch(1)

        # Result table
        self.tableLabel = SubtitleLabel(self.tr("核验结果："))
        setFont(self.tableLabel, UIConstants.SUBTITLE_FONT_SIZE)

        self.tableWidget = TableWidget()
        self.tableWidget.setBorderVisible(True)
        self.tableWidget.setBorderRadius(8)
        self.tableWidget.setWordWrap(False)
        self.tableWidget.setMinimumHeight(UIConstants.TABLE_MIN_HEIGHT)

        # Set table headers
        self.tableWidget.setColumnCount(6)
        self.tableWidget.setHorizontalHeaderLabels([
            self.tr("身份证号"), self.tr("是否合法"), self.tr("性别"),
            self.tr("生日"), self.tr("年龄"), self.tr("地址")
        ])

        # Add all widgets to scroll layout
        self.scrollLayout.addWidget(self.titleLabel)
        self.scrollLayout.addWidget(self.subtitleLabel)
        self.scrollLayout.addSpacing(20)
        self.scrollLayout.addWidget(self.inputLabel)
        self.scrollLayout.addWidget(self.textEdit)
        self.scrollLayout.addLayout(self.buttonLayout)
        self.scrollLayout.addSpacing(20)
        self.scrollLayout.addWidget(self.tableLabel)
        self.scrollLayout.addWidget(self.tableWidget)
        self.scrollLayout.addStretch(1)

        # Set scroll content
        self.scrollArea.setWidget(self.scrollContent)

        # Enable transparent background (must be called after setWidget)
        self.scrollArea.enableTransparentBackground()

        # Add scroll area to main layout
        self.globalLayout.addWidget(self.scrollArea)

    def verifyIDCards(self):
        """验证身份证号"""
        # 获取输入文本
        text = self.textEdit.toPlainText().strip()
        if not text:
            self.showWarning(self.tr("请输入身份证号"))
            return

        # 分割为行
        lines = text.split('\n')
        id_numbers = [line.strip() for line in lines if line.strip()]

        if not id_numbers:
            self.showWarning(self.tr("请输入有效的身份证号"))
            return

        # 验证身份证号
        results = IDCardValidator.validate_multiple_id_numbers(id_numbers)

        # 更新表格
        self.updateTable(results)

        # 显示结果提示
        all_valid = all(result.is_valid for result in results)
        if all_valid:
            self.showSuccess(self.tr("核验完成，全部正确"))
        else:
            self.showWarning(self.tr("核验完成，存在不合法身份证号"))

    def generateIDCards(self):
        """随机生成身份证号"""
        # 生成5个合法的身份证号
        id_numbers = IDCardValidator.generate_multiple_valid_id_numbers(5)

        # 更新输入框
        self.textEdit.setPlainText('\n'.join(id_numbers))

        # 显示提示
        self.showSuccess(self.tr("已生成5个合法的身份证号"))

    def updateTable(self, results: List[IDCardInfo]):
        """更新结果表格"""
        # 清空表格
        self.tableWidget.setRowCount(0)

        # 设置行数
        self.tableWidget.setRowCount(len(results))

        for row, result in enumerate(results):
            # 身份证号
            self.tableWidget.setItem(row, 0, self.createTableItem(result.id_number))

            # 是否合法
            is_valid_text = self.tr("是") if result.is_valid else self.tr("否")
            is_valid_item = self.createTableItem(is_valid_text)
            if not result.is_valid:
                is_valid_item.setForeground(Qt.GlobalColor.red)
            self.tableWidget.setItem(row, 1, is_valid_item)

            if result.is_valid:
                # 性别
                self.tableWidget.setItem(row, 2, self.createTableItem(result.gender))

                # 生日
                self.tableWidget.setItem(row, 3, self.createTableItem(result.birthday))

                # 年龄
                self.tableWidget.setItem(row, 4, self.createTableItem(str(result.age)))

                # 地址（使用超链接按钮）
                address_button = HyperlinkButton(
                    url=f"https://www.bing.com/search?q={result.address_code}",
                    text=result.address_name,
                    parent=self.tableWidget,
                    icon=FluentIcon.LINK
                )
                self.tableWidget.setCellWidget(row, 5, address_button)
            else:
                # 不合法身份证号，其他列留空
                for col in range(2, 6):
                    self.tableWidget.setItem(row, col, self.createTableItem(""))

        # 调整列宽
        self.tableWidget.resizeColumnsToContents()

    def createTableItem(self, text: str):
        """创建表格项"""
        from PySide6.QtWidgets import QTableWidgetItem
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        return item

    def showSuccess(self, message: str):
        """显示成功提示"""
        InfoBar.success(
            title='操作成功',
            content=message,
            position=InfoBarPosition.TOP,
            parent=self
        )

    def showWarning(self, message: str):
        """显示警告提示"""
        InfoBar.warning(
            title='注意',
            content=message,
            position=InfoBarPosition.TOP,
            parent=self
        )