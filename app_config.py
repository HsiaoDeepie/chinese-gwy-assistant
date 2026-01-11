# coding:utf-8
from enum import Enum

from PySide6.QtCore import QLocale
from qfluentwidgets import (
    qconfig,
    QConfig,
    OptionsConfigItem,
    OptionsValidator,
    ConfigSerializer,
    ConfigItem,
)


class Language(Enum):
    """Language enumeration"""

    CHINESE_SIMPLIFIED = "zh_Hans"
    CHINESE_TRADITIONAL = "zh_Hant"

    def to_qlocale(self):
        """将枚举值转换为 QLocale 对象"""
        if self == Language.CHINESE_SIMPLIFIED:
            # 使用更通用的方式创建 QLocale
            return QLocale("zh_CN")
        elif self == Language.CHINESE_TRADITIONAL:
            return QLocale("zh_TW")

    @classmethod
    def from_qlocale(cls, qlocale: QLocale):
        """从 QLocale 对象创建 Language 枚举"""
        # 检查脚本
        script = qlocale.script()
        if script == QLocale.Script.TraditionalHanScript:
            return cls.CHINESE_TRADITIONAL
        elif script == QLocale.Script.SimplifiedHanScript:
            return cls.CHINESE_SIMPLIFIED

        # 检查地区
        territory = qlocale.territory()  # 使用 territory() 替代已弃用的 country()
        if territory in [QLocale.Country.China, QLocale.Country.Singapore]:
            return cls.CHINESE_SIMPLIFIED
        elif territory in [
            QLocale.Country.Taiwan,
            QLocale.Country.HongKong,
            QLocale.Country.Macau,
        ]:
            return cls.CHINESE_TRADITIONAL

        # 默认简体中文
        return cls.CHINESE_SIMPLIFIED


class LanguageSerializer(ConfigSerializer):
    """Language serializer"""

    def serialize(self, value):
        # 直接返回字符串
        return value.value

    def deserialize(self, value: str):
        # 清理输入字符串
        value = value.strip().replace("-", "_")

        # 映射常见格式
        if value in ["zh_CN", "zh_Hans", "zh-Hans"]:
            return Language.CHINESE_SIMPLIFIED
        elif value in ["zh_TW", "zh_Hant", "zh-Hant", "zh_HK", "zh_MO"]:
            return Language.CHINESE_TRADITIONAL
        else:
            # 尝试解析为 QLocale
            try:
                qlocale = QLocale(value)
                return Language.from_qlocale(qlocale)
            except:
                return Language.CHINESE_SIMPLIFIED


class AppConfig(QConfig):
    """App Config"""

    # folders
    # downloadFolder = ConfigItem(
    #     "global", "download", "download", FolderValidator())

    # main window
    dpiScale = OptionsConfigItem(
        "global",
        "dpi",
        "auto",
        OptionsValidator([1, 1.25, 1.5, 1.75, 2, "auto"]),
        restart=True,
    )

    language = OptionsConfigItem(
        "global",
        "lang",
        Language.CHINESE_SIMPLIFIED,
        OptionsValidator(Language),
        LanguageSerializer(),
        restart=True,
    )

    # Online office platform URL
    officeUrl = ConfigItem(
        "global",
        "office_url",
        "https://cn.bing.com/",
        restart=True,
    )

    # Agency name
    agencyName = ConfigItem(
        "global",
        "agency_name",
        "",
        restart=True,
    )

    # Office staff name
    staffName = ConfigItem(
        "global",
        "staff_name",
        "",
        restart=True,
    )

    # Office staff phone number
    staffPhone = ConfigItem(
        "global",
        "staff_phone",
        "",
        restart=True,
    )


YEAR = 2026
AUTHOR = "春晓"
VERSION = "2.0.0"
HELP_URL = "https://pyqt-fluent-widgets.readthedocs.io"


cfg = AppConfig()
qconfig.load("config/app_config.json", cfg)
