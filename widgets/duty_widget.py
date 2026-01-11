import os
import platform
import random
import subprocess

from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget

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
    PrimaryPushButton,
    ComboBox,
    ZhDatePicker,
    Flyout,
    InfoBarIcon,
    FlyoutAnimationType,
)
from qfluentwidgets import qconfig


# Constants for UI configuration
class UIConstants:
    """UI configuration constants"""
    TITLE_FONT_SIZE = 24
    SUBTITLE_FONT_SIZE = 18
    LAYOUT_MARGINS = (40, 30, 40, 20)
    LAYOUT_SPACING = 15


class DutyWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setObjectName("Duty")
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
        self.titleLabel = SubtitleLabel(self.tr("值班管理"))
        setFont(self.titleLabel, UIConstants.TITLE_FONT_SIZE)

        # 值班表生成器标题
        self.shiftTitleLabel = SubtitleLabel(self.tr("值班表生成器"))
        setFont(self.shiftTitleLabel, UIConstants.SUBTITLE_FONT_SIZE)

        # 起始日期选择
        self.dateLayout = QHBoxLayout()
        self.dateLabel = SubtitleLabel(self.tr("起始日期: "))
        setFont(self.dateLabel, 16)
        self.datePicker = ZhDatePicker()
        self.dateLayout.setContentsMargins(0, 20, 0, 0)
        self.dateLayout.addWidget(self.dateLabel)
        self.dateLayout.addWidget(self.datePicker)
        self.dateLayout.addStretch(1)

        # 起始领导选择
        self.leaderLayout = QHBoxLayout()
        self.leaderLabel = SubtitleLabel(self.tr("起始领导: "))
        setFont(self.leaderLabel, 16)
        self.leaderInput = ComboBox()
        self.leaderLayout.addWidget(self.leaderLabel)
        self.leaderLayout.addWidget(self.leaderInput, stretch=1)

        # 起始部门选择
        self.departmentLayout = QHBoxLayout()
        self.departmentLabel = SubtitleLabel(self.tr("起始部门: "))
        setFont(self.departmentLabel, 16)
        self.departmentInput = ComboBox()
        self.departmentLayout.addWidget(self.departmentLabel)
        self.departmentLayout.addWidget(self.departmentInput, stretch=1)

        # 生成按钮
        self.buttonLayout = QHBoxLayout()
        self.generateButton = PrimaryPushButton(self.tr("生成值班表"))
        setFont(self.generateButton, 16)
        self.buttonLayout.addWidget(self.generateButton)
        self.buttonLayout.setContentsMargins(0, 20, 0, 0)

        # Add all widgets to scroll layout
        self.scrollLayout.addWidget(self.titleLabel)
        self.scrollLayout.addWidget(self.shiftTitleLabel)
        self.scrollLayout.addLayout(self.dateLayout)
        self.scrollLayout.addLayout(self.leaderLayout)
        self.scrollLayout.addLayout(self.departmentLayout)
        self.scrollLayout.addLayout(self.buttonLayout)
        self.scrollLayout.addStretch(1)

        # Set scroll content
        self.scrollArea.setWidget(self.scrollContent)

        # Enable transparent background (must be called after setWidget)
        self.scrollArea.enableTransparentBackground()

        # Add scroll area to main layout
        self.globalLayout.addWidget(self.scrollArea)

        # 连接信号
        self.generateButton.clicked.connect(self.generateSchedule)

        # 初始化下拉框
        self.initCombobox()

    def initCombobox(self):
        """初始化领导和部门下拉框（占位函数）"""
        # 这里先添加一些示例数据，后续可以连接到实际的数据源
        self.leaderInput.addItem("张三 局长")
        self.leaderInput.addItem("李四 副局长")
        self.leaderInput.addItem("王五 主任")

        self.departmentInput.addItem("办公室")
        self.departmentInput.addItem("人事处")
        self.departmentInput.addItem("财务处")
        self.departmentInput.addItem("技术部")

    def generateSchedule(self):
        """生成值班表逻辑（占位函数）"""
        try:
            startDate = self.datePicker.getDate()
            leaderInputed = self.leaderInput.text()
            departmentInputed = self.departmentInput.text()

            # 这里调用占位函数，后续可以替换为实际的业务逻辑
            self._placeholderGenerateSchedule(leaderInputed, departmentInputed, startDate)

            Flyout.create(
                icon=InfoBarIcon.SUCCESS,
                title=self.tr("生成成功"),
                content=self.tr("值班表已保存到指定目录"),
                target=self.generateButton,
                parent=self,
                isClosable=True,
                aniType=FlyoutAnimationType.PULL_UP
            )
        except Exception as e:
            Flyout.create(
                icon=InfoBarIcon.ERROR,
                title=self.tr("生成失败"),
                content=str(e),
                target=self.generateButton,
                parent=self,
                isClosable=True,
                aniType=FlyoutAnimationType.PULL_UP
            )

    def _placeholderGenerateSchedule(self, leader: str, department: str, start_date):
        """占位生成函数，后续可以替换为实际业务逻辑"""
        # 这里只是打印信息，后续可以替换为实际的生成逻辑
        print(f"生成值班表 - 起始领导: {leader}, 起始部门: {department}, 起始日期: {start_date}")
        # 可以在这里调用实际的业务逻辑
