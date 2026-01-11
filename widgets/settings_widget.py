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
)
from app_config import cfg, HELP_URL, AUTHOR, VERSION, YEAR
from qfluentwidgets import qconfig


# Constants for UI configuration
class UIConstants:
    """UI configuration constants"""
    TITLE_FONT_SIZE = 24
    SUBTITLE_FONT_SIZE = 18
    LAYOUT_MARGINS = (40, 30, 40, 20)
    # LAYOUT_MARGINS = (0,0,0,0)
    LAYOUT_SPACING = 15


class LineEditSettingCard(SettingCard):
    """Custom setting card with LineEdit for URL input"""

    def __init__(self, configItem, icon, title, content="", parent=None):
        super().__init__(icon, title, content, parent)
        self.configItem = configItem

        # Create LineEdit widget
        self.lineEdit = LineEdit()
        self.lineEdit.setText(cfg.get(configItem))
        self.lineEdit.setClearButtonEnabled(True)
        # self.lineEdit.setPlaceholderText("请输入网址，例如：https://example.com")

        # Connect signals
        self.lineEdit.textChanged.connect(self._onTextChanged)
        self.lineEdit.editingFinished.connect(self._onEditingFinished)

        # Add LineEdit to the card
        self.hBoxLayout.addWidget(self.lineEdit, 0, Qt.AlignmentFlag.AlignRight)
        self.hBoxLayout.addSpacing(16)

    def _onTextChanged(self, text):
        """Update config when text changes"""
        # Update the config item value in memory
        # We'll save it when editing is finished
        pass

    def _onEditingFinished(self):
        """Save config when editing is finished"""
        # Use cfg.set() to trigger config saving
        text = self.lineEdit.text()
        cfg.set(self.configItem, text)


class SettingsWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setObjectName("Settings")
        self.initUI()
        self.__connectSignalToSlot()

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
        self.titleLabel = SubtitleLabel(self.tr("设置"))
        setFont(self.titleLabel, UIConstants.TITLE_FONT_SIZE)
        self.applicationSettingsLabel = SubtitleLabel(self.tr("应用设置"))
        setFont(self.applicationSettingsLabel, UIConstants.SUBTITLE_FONT_SIZE)
        self.agencyNameCard = LineEditSettingCard(
            cfg.agencyName,
            FluentIcon.IOT,
            title=self.tr('单位名称'),
            content=self.tr('设置您的单位或组织的名称'),
        )
        self.officeUrlCard = LineEditSettingCard(
            cfg.officeUrl,
            FluentIcon.GLOBE,
            title=self.tr('在线办公网址'),
            content=self.tr('设置在线办公平台的网址'),
        )
        self.staffNameCard = LineEditSettingCard(
            cfg.staffName,
            FluentIcon.PEOPLE,
            title=self.tr('工作人员姓名'),
            content=self.tr('设置办公室工作人员的姓名'),
        )
        self.staffPhoneCard = LineEditSettingCard(
            cfg.staffPhone,
            FluentIcon.PHONE,
            title=self.tr('工作人员手机号'),
            content=self.tr('设置办公室工作人员的手机号码'),
        )
        self.pageSettingLabel = SubtitleLabel(self.tr("页面设置"))
        setFont(self.pageSettingLabel, UIConstants.SUBTITLE_FONT_SIZE)
        self.themeCard = OptionsSettingCard(
            qconfig.themeMode,
            FluentIcon.BRUSH,
            title=self.tr("应用主题"),
            content=self.tr("更改应用的外观"),
            texts=[
                self.tr("浅色"),
                self.tr("深色"),
                self.tr("跟随系统设置"),
            ],
            parent=self
        )
        self.zoomCard = OptionsSettingCard(
            cfg.dpiScale,
            FluentIcon.ZOOM,
            title=self.tr("界面缩放"),
            content=self.tr("调整组件和字体的大小"),
            texts=[
                "100%",
                "125%",
                "150%",
                "175%",
                "200%",
                self.tr("跟随系统设置"),
            ],
            parent=self
        )
        self.languageCard = ComboBoxSettingCard(
            cfg.language,
            FluentIcon.LANGUAGE,
            title=self.tr('语言'),
            content=self.tr('设置您偏好的界面语言'),
            texts=[self.tr('简体中文'), self.tr('繁體中文')],
        )

        self.aboutSettingLabel = SubtitleLabel(self.tr("软件信息"))

        self.aboutCard = PrimaryPushSettingCard(
            self.tr('查看帮助'),
            FluentIcon.INFO,
            self.tr('关于软件'),
            '© ' + self.tr('Copyright') + f" {YEAR}, {AUTHOR}. " +
            self.tr('Version') + f" {VERSION}",
        )
        self.aboutCard.clicked.connect(self.__showInfoDialog)

        # Add all widgets to scroll layout
        self.scrollLayout.addWidget(self.titleLabel)
        self.scrollLayout.addWidget(self.applicationSettingsLabel)
        self.scrollLayout.addWidget(self.agencyNameCard)
        self.scrollLayout.addWidget(self.officeUrlCard)
        self.scrollLayout.addWidget(self.staffNameCard)
        self.scrollLayout.addWidget(self.staffPhoneCard)
        self.scrollLayout.addWidget(self.pageSettingLabel)
        self.scrollLayout.addWidget(self.themeCard)
        self.scrollLayout.addWidget(self.zoomCard)
        self.scrollLayout.addWidget(self.languageCard)
        self.scrollLayout.addWidget(self.aboutSettingLabel)
        self.scrollLayout.addWidget(self.aboutCard)
        self.scrollLayout.addStretch(1)

        # Set scroll content
        self.scrollArea.setWidget(self.scrollContent)

        # Enable transparent background (must be called after setWidget)
        self.scrollArea.enableTransparentBackground()

        # Add scroll area to main layout
        self.globalLayout.addWidget(self.scrollArea)


    def __connectSignalToSlot(self):
        """ connect signal to slot """
        cfg.appRestartSig.connect(self.__showRestartTooltip)
        qconfig.themeChanged.connect(self.__onThemeChanged)

    def __onThemeChanged(self, theme: Theme):
        """ theme changed slot """
        # change the theme of qfluentwidgets
        setTheme(theme)

        # download folder
        # self.downloadFolderCard.clicked.connect(
        #     self.__onDownloadFolderCardClicked)

        # about
        # self.aboutCard.clicked.connect(self.checkUpdateSig)
        # self.feedbackCard.clicked.connect(
        #     lambda: QDesktopServices.openUrl(QUrl(FEEDBACK_URL)))\
    
    def __showRestartTooltip(self):
        """ show restart tooltip """
        InfoBar.warning(
            '',
            self.tr("设置将在软件重启后生效"),
            parent=self.window()
        )
    
    def __showInfoDialog(self):
        """Show information dialog about the software"""
        info_lines = [
            self.tr("办公助手"),
            "",
            self.tr("软件版本:") + f" {VERSION}",
            self.tr("作者:") + f" {AUTHOR}",
            "",
            self.tr("配置文件说明:"),
            "- " + self.tr("配置文件位于系统配置目录"),
            "- " + self.tr("点击'编辑配置文件'按钮可打开配置目录"),
            "- " + self.tr("支持 Windows, macOS 和 Linux 系统"),
        ]

        info = "\n".join(info_lines)
        dialog = MessageBox(self.tr("软件说明"), info, parent=self)
        dialog.cancelButton.hide()
        dialog.exec()