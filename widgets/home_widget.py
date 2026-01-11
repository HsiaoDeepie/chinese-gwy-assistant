import os
import platform
import random
import subprocess

from PySide6.QtCore import Qt, QSize, QUrl
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget
from PySide6.QtGui import QDesktopServices

from qfluentwidgets import (
    FluentIcon,
    MessageBox,
    PushButton,
    SubtitleLabel,
    setFont,
    SingleDirectionScrollArea,
)

from app_config import cfg


# Constants for UI configuration
class UIConstants:
    """UI configuration constants"""
    TITLE_FONT_SIZE = 24
    SUBTITLE_FONT_SIZE = 18
    APHORISM_FONT_SIZE = 12
    NAV_BUTTON_FONT_SIZE = 18
    NAV_SUBTITLE_FONT_SIZE = 12

    NAV_BUTTON_MIN_WIDTH = 280
    NAV_BUTTON_MIN_HEIGHT = 120
    NAV_BUTTON_ICON_SIZE = 32

    LAYOUT_MARGINS = (40, 30, 40, 20)
    LAYOUT_SPACING = 15
    NAV_BUTTON_MARGINS = (25, 15, 25, 15)
    SUBTITLE_MARGINS = (0, 5, 0, 40)


class HomeWidget(QFrame):
    def __init__(self, parent=None, on_start_workflow=None):
        """
        初始化首页组件

        Args:
            parent: 父组件
            on_start_workflow: 开始工作流程的回调函数
        """
        super().__init__(parent=parent)
        self.setObjectName('Home')
        self.aphorisms = self.load_aphorisms()
        self.on_start_workflow = on_start_workflow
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
        self.titleLayout = QVBoxLayout()
        self.titleLabel = SubtitleLabel(self.tr('欢迎使用智能办公助手'))
        self.subTitleLabel = SubtitleLabel(self.tr('致力于为您提供最贴心的服务💞'))
        setFont(self.titleLabel, UIConstants.TITLE_FONT_SIZE)
        setFont(self.subTitleLabel, UIConstants.SUBTITLE_FONT_SIZE)
        self.subTitleLabel.setContentsMargins(*UIConstants.SUBTITLE_MARGINS)

        # Navigation buttons
        self.navLayout = QVBoxLayout()
        self.startBtn = self.createNavButton(
            FluentIcon.EMBED,
            self.tr('开始使用'),
            self.tr('快速开始您的工作流程'),
        )
        self.templateBtn = self.createNavButton(
            FluentIcon.DOCUMENT,
            self.tr('模板管理'),
            self.tr('编辑和管理您的办公模板'),
        )
        self.settingsBtn = self.createNavButton(
            FluentIcon.GLOBE,
            self.tr('在线办公'),
            self.tr('跳转到在线办公平台'),
        )

        # Aphorism display
        self.aphorismLayout = QHBoxLayout()
        self.aphorismLabel = SubtitleLabel(random.choice(self.aphorisms))
        setFont(self.aphorismLabel, UIConstants.APHORISM_FONT_SIZE)
        self.aphorismLabel.setAlignment(Qt.AlignmentFlag.AlignRight)

        # Assemble interface
        self.titleLayout.addWidget(self.titleLabel)
        self.titleLayout.addWidget(self.subTitleLabel)
        self.navLayout.addWidget(self.startBtn)
        self.navLayout.addWidget(self.templateBtn)
        self.navLayout.addWidget(self.settingsBtn)
        self.aphorismLayout.addWidget(self.aphorismLabel)

        # Add all widgets to scroll layout
        self.scrollLayout.addLayout(self.titleLayout)
        self.scrollLayout.addLayout(self.navLayout)
        self.scrollLayout.addStretch(1)
        self.scrollLayout.addLayout(self.aphorismLayout)

        # Set scroll content
        self.scrollArea.setWidget(self.scrollContent)

        # Enable transparent background (must be called after setWidget)
        self.scrollArea.enableTransparentBackground()

        # Add scroll area to main layout
        self.globalLayout.addWidget(self.scrollArea)

        # Connect signals
        self.startBtn.clicked.connect(self.startWorkflow)
        self.templateBtn.clicked.connect(self.showConfigDir)
        self.settingsBtn.clicked.connect(self.openOfficePlatform)

    def createNavButton(self, icon, title, subtitle):
        """Create navigation button with icon"""
        button = PushButton(icon, '', self)
        button.setMinimumSize(
            UIConstants.NAV_BUTTON_MIN_WIDTH,
            UIConstants.NAV_BUTTON_MIN_HEIGHT
        )
        button.setIconSize(QSize(
            UIConstants.NAV_BUTTON_ICON_SIZE,
            UIConstants.NAV_BUTTON_ICON_SIZE
        ))

        # Custom layout
        layout = QVBoxLayout(button)
        layout.setContentsMargins(*UIConstants.NAV_BUTTON_MARGINS)

        # Title
        titleLabel = SubtitleLabel(title)
        setFont(titleLabel, UIConstants.NAV_BUTTON_FONT_SIZE)
        titleLabel.setAlignment(Qt.AlignmentFlag.AlignLeft)

        # Subtitle
        subLabel = SubtitleLabel(subtitle)
        setFont(subLabel, UIConstants.NAV_SUBTITLE_FONT_SIZE)
        subLabel.setAlignment(Qt.AlignmentFlag.AlignLeft)
        subLabel.setStyleSheet('color: #666666')

        layout.addWidget(titleLabel)
        layout.addWidget(subLabel)
        layout.addStretch()
        return button

    def showConfigDir(self):
        """Open configuration directory based on platform"""
        system = platform.system()

        # Platform-specific configuration
        platform_config = {
            'Windows': {
                'path': os.path.expandvars(r"%LOCALAPPDATA%\springmorning-assistant"),
                'command': 'explorer',
                'args': ['"{path}"']
            },
            'Darwin': {
                'path': os.path.expanduser("~/.local/share/springmorning-assistant"),
                'command': 'open',
                'args': ['{path}']
            },
            'Linux': {
                'path': os.path.expanduser("~/.local/share/springmorning-assistant"),
                'command': 'xdg-open',
                'args': ['{path}']
            }
        }

        config = platform_config.get(system, platform_config['Linux'])

        try:
            config_path = config['path']
            if not os.path.exists(config_path):
                os.makedirs(config_path, exist_ok=True)

            if system == 'Windows':
                # Windows requires special handling for paths with spaces
                subprocess.Popen(f'explorer "{config_path}"', shell=True)
            else:
                subprocess.Popen([config['command'], config_path])

            return True
        except Exception as e:
            print(f"Error opening directory: {e}")
            return False

    def startWorkflow(self):
        """Start the main workflow"""
        if self.on_start_workflow:
            # 如果有回调函数，调用它
            self.on_start_workflow()
        else:
            # 否则打印消息（用于测试）
            print("开始工作流程 - 需要设置回调函数")

    def openOfficePlatform(self):
        """Open online office platform in default browser"""
        try:
            # 使用配置的在线办公网址
            url_str = cfg.officeUrl.value
            if not url_str:
                url_str = "https://cn.bing.com/"

            url = QUrl(url_str)
            QDesktopServices.openUrl(url)
            print(f"正在打开在线办公平台: {url_str}")
        except Exception as e:
            print(f"打开网页时出错: {e}")

    def showInfoDialog(self):
        """Show information dialog about the software"""
        info_lines = [
            "办公助手",
            "",
            "软件版本: 1.0.0",
            "作者: 春晓",
            "",
            "配置文件说明:",
            "- 配置文件位于系统配置目录",
            "- 点击'编辑配置文件'按钮可打开配置目录",
            "- 支持 Windows, macOS 和 Linux 系统",
        ]

        info = "\n".join(info_lines)
        dialog = MessageBox("软件说明", info, parent=self)
        dialog.cancelButton.hide()
        dialog.exec()
    
    def load_aphorisms(self):
        """Load aphorisms from aphorisms.txt file"""
        default_aphorisms = [
            "世界没那么坏，人跟人本来可以好好相处，媒体只是爱放大冲突。"
        ]

        try:
            # Use path relative to project root
            project_root = os.path.dirname(os.path.dirname(__file__))
            file_path = os.path.join(project_root,"resources", "aphorisms.txt")

            if not os.path.exists(file_path):
                print("警告：未找到 aphorisms.txt 文件")
                return default_aphorisms

            with open(file_path, "r", encoding="utf-8") as f:
                # Read and filter non-empty lines efficiently
                aphorisms = [
                    line.strip() for line in f
                    if line.strip()  # Skip empty lines
                ]

            if not aphorisms:
                print("警告：aphorisms.txt 文件为空")
                return default_aphorisms

            return aphorisms

        except Exception as e:
            print(f"加载箴言时出错: {e}")
            return ["加载箴言时发生错误，请检查文件格式。"]