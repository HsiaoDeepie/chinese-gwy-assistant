import sys
import os

from PySide6.QtCore import Qt, QLocale, QTranslator
from PySide6.QtWidgets import QApplication, QFrame, QHBoxLayout
from PySide6.QtGui import QIcon
from qfluentwidgets import NavigationItemPosition, FluentWindow, SubtitleLabel, setFont, FluentTranslator
from qfluentwidgets import FluentIcon
from qfluentwidgets import setCustomStyleSheet

# 导入自定义的HomeWidget
from widgets import HomeWidget,DutyWidget,IntroLetterWidget,IDCardWidget,SettingsWidget,MeetingRegistrationWidget,ConsultationResponseWidget,QuickLetterheadWidget
# 导入设置界面和配置
# from app_setting_interface import AppSettingInterface
from app_config import cfg, Language



class Widget(QFrame):

    def __init__(self, text: str, parent=None):
        super().__init__(parent=parent)
        self.label = SubtitleLabel(text, self)
        self.hBoxLayout = QHBoxLayout(self)

        setFont(self.label, 24)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hBoxLayout.addWidget(self.label, 1, Qt.AlignmentFlag.AlignCenter)

        # 必须给子界面设置全局唯一的对象名
        self.setObjectName(text.replace(' ', '-'))


class Window(FluentWindow):
    """ 主界面 """

    def __init__(self):
        super().__init__()
        # 创建子界面，使用自定义的HomeWidget
        self.homeInterface = HomeWidget(self)
        self.dutyInterface = DutyWidget(self)
        self.meetingRegistrationInterface = MeetingRegistrationWidget(self)
        self.consultationResponseInterface = ConsultationResponseWidget(self)
        self.quickLetterheadInterface = QuickLetterheadWidget(self)
        self.introLetterInterface = IntroLetterWidget(self)
        self.idCardInterface = IDCardWidget(self)
        self.settingInterface = SettingsWidget(self)

        self.initNavigation()
        self.initWindow()

    def initNavigation(self):
        self.addSubInterface(self.homeInterface, FluentIcon.HOME, self.tr('首页'))
        self.addSubInterface(self.dutyInterface, FluentIcon.LEAF, '值班表生成')
        self.addSubInterface(self.meetingRegistrationInterface, FluentIcon.SYNC, '会议报名表生成')
        self.addSubInterface(self.consultationResponseInterface, FluentIcon.FEEDBACK, '征求意见复函')
        self.addSubInterface(self.quickLetterheadInterface, FluentIcon.DOCUMENT, '快速生成小红头')
        self.addSubInterface(self.introLetterInterface, FluentIcon.SEND, '介绍信生成')
        self.addSubInterface(self.idCardInterface, FluentIcon.ROBOT, self.tr('身份证核验'))
        self.addSubInterface(self.settingInterface, FluentIcon.SETTING, self.tr('设置'), NavigationItemPosition.BOTTOM)

    def initWindow(self):
        self.resize(900, 700)
        self.setWindowIcon(QIcon(':/qfluentwidgets/images/logo.png'))
        self.setWindowTitle(self.tr('春晓办公助手'))


if __name__ == '__main__':
    # enable dpi scale
    if cfg.get(cfg.dpiScale) == "auto":
        QApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    else:
        os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"
        os.environ["QT_SCALE_FACTOR"] = str(cfg.get(cfg.dpiScale))

    app = QApplication(sys.argv)

    # internationalization
    language = cfg.get(cfg.language)
    locale = language.to_qlocale()
    fluentTranslator = FluentTranslator(locale)
    settingTranslator = QTranslator()
    # 加载编译后的qm文件
    qm_file = f"/settings.{language.value}.qm"
    settingTranslator.load(qm_file)

    app.installTranslator(fluentTranslator)
    app.installTranslator(settingTranslator)

    # create main window
    w = Window()
    w.show()

    app.exec()
