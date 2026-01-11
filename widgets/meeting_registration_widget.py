import os
import platform
import random
import subprocess
from datetime import datetime
from typing import List
import openpyxl as xlsx

from PySide6.QtCore import Qt, QSize, Signal, QEvent
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget, QFileDialog, QComboBox, QListWidget, QLineEdit, QCheckBox, QListWidgetItem
from PySide6.QtGui import QCursor

from qfluentwidgets import (
    FluentIcon,
    MessageBox,
    PushButton,
    SubtitleLabel,
    qconfig,
    setFont,
    QConfig,
    OptionsConfigItem,
    OptionsValidator,
    ComboBoxSettingCard,
    OptionsSettingCard,
    SettingCardGroup,
    setTheme,
    Theme,
    InfoBar,
    HyperlinkCard,
    PrimaryPushSettingCard,
    SettingCard,
    LineEdit,
    SingleDirectionScrollArea,
    RadioButton,
    PrimaryPushButton,
    TextEdit,
    InfoBarPosition,
)
from qfluentwidgets import qconfig

from app_config import cfg
from models.meeting_models import MeetingLeaderModel as 参会领导模型
from utils.word_processor import WordTemplateProcessor


# MultiSelectComboBox component (copied from TrixieOfficeAssistant)
class MultiSelectComboBox(QComboBox):
    selectionChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCustomStyle()
        self._list_widget = QListWidget(self)
        self._line_edit = QLineEdit(self)

        self._line_edit.setReadOnly(True)
        self._line_edit.installEventFilter(self)

        self.setModel(self._list_widget.model())
        self.setView(self._list_widget)
        self.setLineEdit(self._line_edit)

        self.activated.connect(self._item_clicked)

    def hidePopup(self):
        width = self.width()
        height = self._list_widget.height()
        x = (
            QCursor.pos().x()
            - self.mapToGlobal(self.geometry().topLeft()).x()
            + self.geometry().x()
        )
        y = (
            QCursor.pos().y()
            - self.mapToGlobal(self.geometry().topLeft()).y()
            + self.geometry().y()
        )

        if x >= 0 and x <= width and y >= self.height() and y <= height + self.height():
            # Item was clicked, do not hide popup
            pass
        else:
            super().hidePopup()

    def _state_changed(self, state):
        selected_data = ""
        count = self._list_widget.count()

        for i in range(count):
            widget = self._list_widget.itemWidget(self._list_widget.item(i))
            check_box = widget

            if check_box.isChecked():
                selected_data += check_box.text() + ";"

        if selected_data.endswith(";"):
            selected_data = selected_data[:-1]

        if selected_data:
            self._line_edit.setText(selected_data)
        else:
            self._line_edit.clear()

        self._line_edit.setToolTip(selected_data)
        self.selectionChanged.emit()

    def addItem(self, text, userData=None):
        list_widget_item = QListWidgetItem(self._list_widget)
        check_box = QCheckBox(self)
        check_box.setText(text)
        self._list_widget.addItem(list_widget_item)
        self._list_widget.setItemWidget(list_widget_item, check_box)
        check_box.stateChanged.connect(self._state_changed)

    def currentText(self):
        if not self._line_edit.text():
            return []
        return self._line_edit.text().split(';')

    def addItems(self, texts):
        for text in texts:
            self.addItem(text)

    def count(self):
        return self._list_widget.count()

    def _item_clicked(self, index):
        widget = self._list_widget.itemWidget(self._list_widget.item(index))
        check_box = widget
        check_box.setChecked(not check_box.isChecked())

    def setPlaceHolderText(self, place_holder_text):
        self._line_edit.setPlaceholderText(place_holder_text)

    def clear(self):
        self._list_widget.clear()

    def wheelEvent(self, event):
        # Do not handle the wheel event
        pass

    def eventFilter(self, obj, event):
        if obj == self._line_edit and event.type() == QEvent.MouseButtonRelease:
            self.showPopup()
            return False
        return False

    def keyPressEvent(self, event):
        # Do not handle key event
        pass

    def setCurrentText(self, text):
        if isinstance(text, str):
            pass
        elif isinstance(text, list):
            count = self._list_widget.count()
            for i in range(count):
                widget = self._list_widget.itemWidget(self._list_widget.item(i))
                check_box = widget
                check_box_string = check_box.text()
                if check_box_string in text:
                    check_box.setChecked(True)

    def resetSelection(self):
        count = self._list_widget.count()
        for i in range(count):
            widget = self._list_widget.itemWidget(self._list_widget.item(i))
            check_box = widget
            check_box.setChecked(False)

    # 创建并设置更详细的样式
    def setCustomStyle(self):
        self.setStyleSheet(
            """
            /* 主控件样式 */
            QComboBox {
                height: 32px;
                padding: 0 8px;
                border: 1px solid #ccc;
                border-radius: 4px;
                background: white;
            }

            QComboBox:hover {
                border-color: #aaa;
            }

            /* 下拉列表样式 */
            QComboBox QAbstractItemView {
                min-width: 200px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background: white;
                selection-background-color: transparent;
                outline: none;
            }

            /* 列表项样式 */
            QListView::item {
                height: 32px;
                padding: 0 8px;
                border-bottom: 1px solid #f0f0f0;
            }

            QListView::item:hover {
                background: #f5f5f5;
            }

            /* 复选框样式 */
            QCheckBox {
                spacing: 8px;
                padding-left: 4px;
                font-size: 14px;
            }

            QCheckBox::indicator {
                width: 16px;
                height: 16px;
            }

            /* 文本框样式 */
            QLineEdit {
                border: none;
                padding: 0;
                background: transparent;
            }
        """
        )


# Constants for UI configuration
class UIConstants:
    """UI configuration constants"""
    TITLE_FONT_SIZE = 24
    SUBTITLE_FONT_SIZE = 18
    LABEL_FONT_SIZE = 16
    LAYOUT_MARGINS = (40, 30, 40, 20)
    LAYOUT_SPACING = 15
    INPUT_SPACING = 10


class MeetingRegistrationWidget(QFrame):
    """会议报名表生成界面"""

    # 信号：文档生成完成
    documentGenerated = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setObjectName("MeetingRegistration")
        self.word_processor = WordTemplateProcessor()
        self.initUI()

    def initUI(self):
        # Create main layout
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

        # Title section (inside scroll area)
        self.titleLabel = SubtitleLabel(self.tr("会议报名表生成"))
        setFont(self.titleLabel, UIConstants.TITLE_FONT_SIZE)

        # 会议类型选择
        self.meetingTypeLayout = QHBoxLayout()
        self.meetingTypeLabel = SubtitleLabel(self.tr("类型:"))
        setFont(self.meetingTypeLabel, UIConstants.LABEL_FONT_SIZE)
        self.typeReadHeader = RadioButton(self.tr("小红头"))
        self.typeReceiptTable = RadioButton(self.tr("报名回执表格"))
        self.typeReadHeader.setChecked(True)  # 默认选择小红头

        self.meetingTypeLayout.addWidget(self.meetingTypeLabel)
        self.meetingTypeLayout.addWidget(self.typeReadHeader)
        self.meetingTypeLayout.addWidget(self.typeReceiptTable)
        self.meetingTypeLayout.addStretch(1)

        # 会议名称输入
        self.meetingNameLayout = QHBoxLayout()
        self.meetingNameLabel = SubtitleLabel(self.tr("会议名称:"))
        setFont(self.meetingNameLabel, UIConstants.LABEL_FONT_SIZE)
        self.meetingNameInput = LineEdit()
        self.meetingNameInput.setPlaceholderText(self.tr("请输入会议名称"))

        self.meetingNameLayout.addWidget(self.meetingNameLabel)
        self.meetingNameLayout.addWidget(self.meetingNameInput, stretch=1)

        # 参会领导选择
        self.attendeeLayout = QHBoxLayout()
        self.attendeeLabel = SubtitleLabel(self.tr("参会领导:"))
        setFont(self.attendeeLabel, UIConstants.LABEL_FONT_SIZE)
        self.attendeeInput = MultiSelectComboBox()
        self.initComboBox()

        self.attendeeLayout.addWidget(self.attendeeLabel)
        self.attendeeLayout.addWidget(self.attendeeInput, stretch=1)

        # 补充人员
        self.supplyLayout = QVBoxLayout()
        self.supplyLabel = SubtitleLabel(self.tr("补充人员:"))
        setFont(self.supplyLabel, UIConstants.LABEL_FONT_SIZE)
        self.supplyLayout.addWidget(self.supplyLabel)

        # 补充人员容器
        self.supplyContainer = QWidget()
        self.supplyContainerLayout = QVBoxLayout(self.supplyContainer)
        self.supplyContainerLayout.setContentsMargins(0, 0, 0, 0)
        self.supplyContainerLayout.setSpacing(UIConstants.INPUT_SPACING)

        # 添加第一行补充人员
        self.addSupplyRow()

        self.supplyLayout.addWidget(self.supplyContainer)

        # 生成按钮
        self.generateButton = PrimaryPushButton(self.tr("生成报名表"))
        self.generateButton.clicked.connect(self.generateDocument)

        # 添加所有部件到布局
        self.scrollLayout.addWidget(self.titleLabel)
        self.scrollLayout.addSpacing(20)
        self.scrollLayout.addLayout(self.meetingTypeLayout)
        self.scrollLayout.addSpacing(UIConstants.INPUT_SPACING)
        self.scrollLayout.addLayout(self.meetingNameLayout)
        self.scrollLayout.addSpacing(UIConstants.INPUT_SPACING)
        self.scrollLayout.addLayout(self.attendeeLayout)
        self.scrollLayout.addSpacing(UIConstants.INPUT_SPACING)
        self.scrollLayout.addLayout(self.supplyLayout)
        self.scrollLayout.addSpacing(30)
        self.scrollLayout.addWidget(self.generateButton)
        self.scrollLayout.addStretch(1)

        # Set scroll content
        self.scrollArea.setWidget(self.scrollContent)

        # Enable transparent background (must be called after setWidget)
        self.scrollArea.enableTransparentBackground()

        # Add scroll area to main layout
        self.globalLayout.addWidget(self.scrollArea)

    # ==================== 辅助方法 ====================

    def addSupplyRow(self):
        """添加补充人员行"""
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)

        # 创建输入框并设置占位文本
        nameInput = LineEdit()
        nameInput.setPlaceholderText(self.tr("姓名"))
        positionInput = LineEdit()
        positionInput.setPlaceholderText(self.tr("职务"))
        phoneInput = LineEdit()
        phoneInput.setPlaceholderText(self.tr("手机号"))

        # 当姓名输入变化时检查是否需要添加新行
        nameInput.textChanged.connect(self.checkAddNewRow)

        # 将输入框添加到布局
        layout.addWidget(nameInput)
        layout.addWidget(positionInput)
        layout.addWidget(phoneInput)

        # 添加行到容器布局
        self.supplyContainerLayout.addWidget(row)

        # 返回创建的行对象以便后续访问
        return row

    def checkAddNewRow(self):
        """检查是否需要添加新行"""
        # 获取最后一行
        if self.supplyContainerLayout.count() == 0:
            return

        last_item = self.supplyContainerLayout.itemAt(self.supplyContainerLayout.count() - 1)
        if not last_item:
            return

        last_row = last_item.widget()
        if not last_row:
            return

        # 检查最后一行是否有内容
        values = self.getRowValues(last_row)
        if values['name'].strip():
            self.addSupplyRow()

    def getRowValues(self, row_widget):
        """获取一行输入框的值"""
        # 获取行布局中的所有输入框
        inputs = row_widget.findChildren(LineEdit)

        # 确保有3个输入框：姓名、职务、手机号
        if len(inputs) == 3:
            return {
                'name': inputs[0].text().strip(),
                'position': inputs[1].text().strip(),
                'phone': inputs[2].text().strip()
            }
        return {'name': '', 'position': '', 'phone': ''}

    def getSupplyPeople(self) -> List[参会领导模型]:
        """获取所有补充人员信息"""
        supply_people: List[参会领导模型] = []

        # 遍历所有补充人员行
        for i in range(self.supplyContainerLayout.count()):
            row_item = self.supplyContainerLayout.itemAt(i)
            if row_item:
                row_widget = row_item.widget()
                if row_widget:
                    values = self.getRowValues(row_widget)

                    # 如果姓名不为空，则添加到结果中
                    if values['name']:
                        supply_people.append(参会领导模型(values['name'], values['position'], values['phone']))

        return supply_people

    def getSelectedPeople(self) -> List[参会领导模型]:
        """获取所有选中人员（领导 + 补充）"""
        selected: List[参会领导模型] = []

        # 获取选中的领导
        leaderSelected = self.attendeeInput.currentText()
        for leader in leaderSelected:
            # 分割领导信息（姓名、职务、手机号）
            parts = leader.split(' ')
            # 确保分割后有3部分，不足则用空字符串补齐
            if len(parts) < 3:
                parts += [''] * (3 - len(parts))
            selected.append(参会领导模型(parts[0], parts[1], parts[2]))

        # 获取补充人员
        supply_people = self.getSupplyPeople()
        selected.extend(supply_people)

        return selected

    def initComboBox(self):
        """初始化下拉框数据"""
        try:
            data = self.loadLeaderList()
            for d in data:
                self.attendeeInput.addItem(f"{d.姓名} {d.职务} {d.手机号}")
        except Exception as e:
            self.showErrorInfoBar(self.tr(f"加载领导名单失败: {str(e)}"), InfoBarPosition.TOP)

    def loadLeaderList(self) -> List[参会领导模型]:
        """加载领导和主任名单表格"""
        # 使用默认路径：%LOCALAPPDATA%/springmorning-assistant/带班领导名单.xlsx
        local_app_data = os.environ.get('LOCALAPPDATA', '')
        if not local_app_data:
            local_app_data = os.path.join(os.path.expanduser('~'), 'AppData', 'Local')

        excel_path = os.path.join(
            local_app_data,
            'springmorning-assistant',
            '带班领导名单.xlsx'
        )

        if not os.path.exists(excel_path):
            raise FileNotFoundError(f"领导名单文件不存在: {excel_path}")

        wb = xlsx.load_workbook(excel_path)
        ws = wb.active

        data: List[参会领导模型] = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is None and row[1] is None and row[2] is None:
                break
            # 从Excel读取：姓名、职务、手机号（跳过办公电话列）
            data.append(参会领导模型(row[0], row[1], row[3]))  # row[3]是手机号

        return data

    # ==================== Word文档生成方法 ====================

    def generateReceiptTableDocument(self, data: List[参会领导模型], meeting_name: str) -> str:
        """生成报名回执表格文档"""
        # 构建表格内容
        table_rows = []
        for person in data:
            # 格式：单位名称 姓名 职务 手机号
            table_rows.append(f"{cfg.get(cfg.agencyName) or '单位名称'}\t{person.姓名}\t{person.职务}\t{person.手机号}")

        # 将表格行连接成字符串，每行用换行符分隔
        table_content = "\n".join(table_rows)

        # 获取工作人员信息
        staff_name = cfg.get(cfg.staffName) or "STAFFNAME"
        staff_phone = cfg.get(cfg.staffPhone) or "STAFFPHONE"

        # 准备替换内容
        replacements = {
            "MEETING_NAME": meeting_name,
            "TABLE_ROWS": table_content,
            "STAFFNAME": staff_name,
            "STAFFPHONE": staff_phone
        }

        # 生成输出路径
        output_dir = os.path.join(os.path.expanduser('~'), 'Desktop')
        output_path = os.path.join(output_dir, f"{meeting_name}参会人员名单.docx")

        # 使用WordTemplateProcessor处理模板
        # 注意：需要创建专门的报名回执表格模板处理器
        local_app_data = os.environ.get('LOCALAPPDATA', '')
        if not local_app_data:
            local_app_data = os.path.join(os.path.expanduser('~'), 'AppData', 'Local')

        template_path = os.path.join(
            local_app_data,
            'springmorning-assistant',
            '报名回执表格模板.docx'
        )

        if not os.path.exists(template_path):
            raise FileNotFoundError(f"报名回执表格模板不存在: {template_path}")

        # 创建专门的处理器
        receipt_processor = WordTemplateProcessor(template_path)
        success = receipt_processor.process_template(replacements, output_path)

        if not success:
            raise Exception("生成报名回执表格失败")

        return output_path

    def generateRedHeaderDocument(self, data: List[参会领导模型], meeting_name: str) -> str:
        """生成小红头文档"""
        # 获取单位名称
        agency_name = cfg.get(cfg.agencyName) or "单位名称"

        # 构建参会人员列表
        attendee_list = []
        for person in data:
            name = person.姓名
            if len(name) == 2:
                name = name[0] + '  ' + name[1]
            attendee_list.append(f"{name}    {person.职务}    {person.手机号}")

        # 将参会人员列表连接成字符串
        attendees_content = "\n".join(attendee_list)

        # 准备替换内容 - 注意：ADDRESSEE替换为空字符串会移除整个"ADDRESSEE:"行
        replacements = {
            "LETTERHEAD": agency_name,
            "DOCUMENT_TITLE": f"{meeting_name}参会人员名单",
            "ADDRESSEE": "",  # 替换为空字符串，word_processor.py会移除整个"ADDRESSEE:"行
            "BODY": attendees_content,
            "AGENCY_NAME": agency_name,
            "YYYY年MM月DD日": datetime.now().strftime("%Y年%#m月%#d日")
        }

        # 生成输出路径 - 格式：[单位名称]会议名称参会人员名单.docx
        output_dir = os.path.join(os.path.expanduser('~'), 'Desktop')
        output_path = os.path.join(output_dir, f"{agency_name}{meeting_name}参会人员名单.docx")

        # 使用WordTemplateProcessor处理模板
        success = self.word_processor.process_template(replacements, output_path)

        if not success:
            raise Exception("生成小红头文档失败")

        return output_path

    # ==================== 主生成方法 ====================

    def generateDocument(self):
        """生成文档"""
        try:
            # 验证输入
            meeting_name = self.meetingNameInput.text().strip()
            if not meeting_name:
                self.showInfoBar(self.tr("请输入会议名称"), InfoBarPosition.TOP)
                return

            all_people = self.getSelectedPeople()
            if not all_people:
                self.showInfoBar(self.tr("请选择参会人员或添加补充人员"), InfoBarPosition.TOP)
                return

            # 生成文档
            if self.typeReadHeader.isChecked():
                output_path = self.generateRedHeaderDocument(all_people, meeting_name)
            else:
                output_path = self.generateReceiptTableDocument(all_people, meeting_name)

            # 显示成功信息
            self.showSuccessInfoBar(
                self.tr(f"文档已生成: {os.path.basename(output_path)}"),
                InfoBarPosition.TOP
            )
            self.documentGenerated.emit(output_path)

            # 询问是否打开文档
            self.askOpenDocument(output_path)

        except Exception as e:
            self.showErrorInfoBar(
                self.tr(f"文档生成失败: {str(e)}"),
                InfoBarPosition.TOP
            )

    def askOpenDocument(self, file_path):
        """询问是否打开文档"""
        w = MessageBox(
            self.tr("文档生成成功"),
            self.tr(f"文档已保存到:\\n{file_path}\\n\\n是否要打开文档？"),
            self
        )

        # 设置按钮文本
        w.yesButton.setText(self.tr("打开文档"))
        w.cancelButton.setText(self.tr("关闭"))

        if w.exec():
            # 打开文档
            self.openDocument(file_path)

    def openDocument(self, file_path):
        """打开文档"""
        try:
            if platform.system() == 'Windows':
                os.startfile(file_path)
            elif platform.system() == 'Darwin':  # macOS
                subprocess.call(['open', file_path])
            else:  # Linux
                subprocess.call(['xdg-open', file_path])
        except Exception as e:
            self.showErrorInfoBar(
                self.tr(f"打开文档失败: {str(e)}"),
                InfoBarPosition.TOP
            )

    # ==================== 信息条显示方法 ====================

    def showInfoBar(self, content: str, position: InfoBarPosition):
        """显示信息条"""
        InfoBar.info(
            title=self.tr("提示"),
            content=content,
            orient=Qt.Horizontal,
            isClosable=True,
            position=position,
            duration=2000,
            parent=self
        )

    def showSuccessInfoBar(self, content: str, position: InfoBarPosition):
        """显示成功信息条"""
        InfoBar.success(
            title=self.tr("成功"),
            content=content,
            orient=Qt.Horizontal,
            isClosable=True,
            position=position,
            duration=3000,
            parent=self
        )

    def showWarningInfoBar(self, content: str, position: InfoBarPosition):
        """显示警告信息条"""
        InfoBar.warning(
            title=self.tr("警告"),
            content=content,
            orient=Qt.Horizontal,
            isClosable=True,
            position=position,
            duration=4000,
            parent=self
        )

    def showErrorInfoBar(self, content: str, position: InfoBarPosition):
        """显示错误信息条"""
        InfoBar.error(
            title=self.tr("错误"),
            content=content,
            orient=Qt.Horizontal,
            isClosable=True,
            position=position,
            duration=5000,
            parent=self
        )
