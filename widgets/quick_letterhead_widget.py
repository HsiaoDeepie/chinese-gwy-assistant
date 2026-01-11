import os
import platform
import subprocess
from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget, QFileDialog

from qfluentwidgets import (
    FluentIcon,
    MessageBox,
    SubtitleLabel,
    setFont,
    InfoBar,
    PrimaryPushButton,
    InfoBarPosition,
    LineEdit,
    SingleDirectionScrollArea,
    TextEdit,
    CheckBox
)

from app_config import cfg
from utils.word_processor import WordTemplateProcessor


# Constants for UI configuration
class UIConstants:
    """UI configuration constants"""
    TITLE_FONT_SIZE = 24
    SUBTITLE_FONT_SIZE = 18
    LABEL_FONT_SIZE = 16
    LAYOUT_MARGINS = (40, 30, 40, 20)
    LAYOUT_SPACING = 15
    INPUT_SPACING = 10


class QuickLetterheadWidget(QFrame):
    """快速生成小红头界面"""

    # 信号：文档生成完成
    documentGenerated = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setObjectName("QuickLetterhead")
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
        self.titleLabel = SubtitleLabel(self.tr("快速生成小红头"))
        setFont(self.titleLabel, UIConstants.TITLE_FONT_SIZE)

        # 获取配置的单位名称
        agency_name = cfg.get(cfg.agencyName)
        if not agency_name:
            agency_name = "请先在设置中配置单位名称"

        # 单位名称显示
        self.agencyLabel = SubtitleLabel(self.tr("单位名称"))
        setFont(self.agencyLabel, UIConstants.LABEL_FONT_SIZE)
        self.agencyValueLabel = SubtitleLabel(agency_name)
        setFont(self.agencyValueLabel, UIConstants.LABEL_FONT_SIZE - 2)

        agency_layout = QHBoxLayout()
        agency_layout.addWidget(self.agencyLabel)
        agency_layout.addWidget(self.agencyValueLabel)
        agency_layout.addStretch(1)

        # 公文标题输入（一行布局）
        self.documentTitleLayout = QHBoxLayout()
        self.documentTitleLabel = SubtitleLabel(self.tr("公文标题"))
        setFont(self.documentTitleLabel, UIConstants.LABEL_FONT_SIZE)
        self.documentTitleInput = LineEdit()
        self.documentTitleInput.setPlaceholderText(self.tr("请输入公文标题"))
        self.documentTitleInput.textChanged.connect(self.updatePreview)

        self.documentTitleLayout.addWidget(self.documentTitleLabel)
        self.documentTitleLayout.addWidget(self.documentTitleInput, stretch=1)

        # 主送单位输入（一行布局）
        self.addresseeLayout = QHBoxLayout()
        self.addresseeLabel = SubtitleLabel(self.tr("主送单位"))
        setFont(self.addresseeLabel, UIConstants.LABEL_FONT_SIZE)
        self.addresseeInput = LineEdit()
        self.addresseeInput.setPlaceholderText(self.tr("请输入主送单位"))
        self.addresseeInput.textChanged.connect(self.updatePreview)

        self.addresseeLayout.addWidget(self.addresseeLabel)
        self.addresseeLayout.addWidget(self.addresseeInput, stretch=1)

        # 公文内容输入（多行文本域）
        self.bodyLayout = QHBoxLayout()
        self.bodyLabel = SubtitleLabel(self.tr("公文内容"))
        setFont(self.bodyLabel, UIConstants.LABEL_FONT_SIZE)
        self.bodyInput = TextEdit()
        self.bodyInput.setPlaceholderText(self.tr("请输入公文内容"))
        self.bodyInput.setMinimumHeight(150)
        self.bodyInput.textChanged.connect(self.updatePreview)

        self.bodyLayout.addWidget(self.bodyLabel)
        self.bodyLayout.addWidget(self.bodyInput, stretch=1)

        # 选项复选框（在同一行）
        self.optionsLayout = QHBoxLayout()

        # 包含公文标题复选框
        self.includeTitleCheckbox = CheckBox(self.tr("包含公文标题"))
        self.includeTitleCheckbox.setChecked(True)
        self.includeTitleCheckbox.stateChanged.connect(self.updatePreview)

        # 包含主送单位复选框
        self.includeAddresseeCheckbox = CheckBox(self.tr("包含主送单位"))
        self.includeAddresseeCheckbox.setChecked(True)
        self.includeAddresseeCheckbox.stateChanged.connect(self.updatePreview)

        # 包含发文机关署名和成文日期复选框
        self.includeAgencyAndDateCheckbox = CheckBox(self.tr("包含发文机关署名和成文日期"))
        self.includeAgencyAndDateCheckbox.setChecked(True)
        self.includeAgencyAndDateCheckbox.stateChanged.connect(self.updatePreview)

        self.optionsLayout.addWidget(self.includeTitleCheckbox)
        self.optionsLayout.addSpacing(20)
        self.optionsLayout.addWidget(self.includeAddresseeCheckbox)
        self.optionsLayout.addSpacing(20)
        self.optionsLayout.addWidget(self.includeAgencyAndDateCheckbox)
        self.optionsLayout.addStretch(1)

        # 内容预览
        self.previewLabel = SubtitleLabel(self.tr("内容预览"))
        setFont(self.previewLabel, UIConstants.LABEL_FONT_SIZE)
        self.previewContent = TextEdit()
        self.previewContent.setReadOnly(True)
        self.previewContent.setMinimumHeight(300)

        # 生成按钮
        self.generateButton = PrimaryPushButton(self.tr("生成文档"))
        self.generateButton.clicked.connect(self.generateDocument)

        # 检查模板文件是否存在
        if not self.word_processor.check_template_exists():
            self.showTemplateWarning()

        # 添加所有部件到布局
        self.scrollLayout.addWidget(self.titleLabel)
        self.scrollLayout.addSpacing(20)
        self.scrollLayout.addLayout(agency_layout)
        self.scrollLayout.addSpacing(UIConstants.INPUT_SPACING)
        self.scrollLayout.addLayout(self.documentTitleLayout)
        self.scrollLayout.addSpacing(UIConstants.INPUT_SPACING)
        self.scrollLayout.addLayout(self.addresseeLayout)
        self.scrollLayout.addSpacing(UIConstants.INPUT_SPACING)
        self.scrollLayout.addLayout(self.bodyLayout)
        self.scrollLayout.addSpacing(UIConstants.INPUT_SPACING)
        self.scrollLayout.addLayout(self.optionsLayout)
        self.scrollLayout.addSpacing(UIConstants.INPUT_SPACING)
        self.scrollLayout.addWidget(self.previewLabel)
        self.scrollLayout.addWidget(self.previewContent)
        self.scrollLayout.addSpacing(30)
        self.scrollLayout.addWidget(self.generateButton)
        self.scrollLayout.addStretch(1)

        # Set scroll content
        self.scrollArea.setWidget(self.scrollContent)

        # Enable transparent background (must be called after setWidget)
        self.scrollArea.enableTransparentBackground()

        # Add scroll area to main layout
        self.globalLayout.addWidget(self.scrollArea)

        # 初始更新预览
        self.updatePreview()

    def updatePreview(self):
        """更新预览内容"""
        # 获取配置的单位名称
        agency_name = cfg.get(cfg.agencyName)
        if not agency_name:
            agency_name = "[请配置单位名称]"

        # 获取输入值
        document_title = self.documentTitleInput.text().strip() or "[公文标题]"
        addressee = self.addresseeInput.text().strip() or "[主送单位]"
        body = self.bodyInput.toPlainText().strip() or "[公文内容]"

        # 获取当前日期（去掉0占位）
        current_date = datetime.now()
        try:
            date_str = current_date.strftime("%Y年%-m月%-d日")
        except ValueError:
            # Windows系统可能需要使用#代替-
            date_str = current_date.strftime("%Y年%#m月%#d日")

        # 构建预览文本
        preview_lines = []

        # 单位名称（始终显示）
        preview_lines.append(agency_name)
        preview_lines.append("")  # 空行

        # 公文标题（根据复选框决定）
        if self.includeTitleCheckbox.isChecked():
            preview_lines.append(document_title)
            preview_lines.append("")  # 空行

        # 主送单位（根据复选框决定）
        if self.includeAddresseeCheckbox.isChecked():
            preview_lines.append(f"{addressee}:")
            preview_lines.append("")  # 空行

        # 公文内容（始终显示）
        preview_lines.append(body)
        preview_lines.append("")  # 空行

        # 发文机关署名和成文日期（根据复选框决定）
        if self.includeAgencyAndDateCheckbox.isChecked():
            preview_lines.append(agency_name)
            preview_lines.append(date_str)

        # 生成预览文本
        preview_text = "\n".join(preview_lines)

        # 设置预览内容
        self.previewContent.setText(preview_text.strip())

    def generateDocument(self):
        """生成文档"""
        # 检查模板是否存在
        if not self.word_processor.check_template_exists():
            self.showTemplateError()
            return

        # 获取输入值
        document_title = self.documentTitleInput.text().strip()
        addressee = self.addresseeInput.text().strip()
        body = self.bodyInput.toPlainText().strip()

        # 验证输入
        if not document_title:
            self.showInfoBar(self.tr("请输入公文标题"), InfoBarPosition.TOP)
            return
        if not addressee:
            self.showInfoBar(self.tr("请输入主送单位"), InfoBarPosition.TOP)
            return
        if not body:
            self.showInfoBar(self.tr("请输入公文内容"), InfoBarPosition.TOP)
            return

        # 获取单位名称用于文件名
        agency_name = cfg.get(cfg.agencyName)
        if not agency_name:
            agency_name = "单位名称"

        # 生成文件名：单位名称_公文标题.docx
        def clean_filename(text):
            # 移除Windows文件名中的非法字符
            illegal_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
            for char in illegal_chars:
                text = text.replace(char, '')
            return text.strip()

        clean_agency = clean_filename(agency_name)
        clean_title = clean_filename(document_title)

        default_filename = f"{clean_agency}_{clean_title}.docx"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            self.tr("保存文档"),
            default_filename,
            self.tr("Word文档 (*.docx)")
        )

        if not file_path:
            return  # 用户取消了保存

        # 确保文件扩展名正确
        if not file_path.lower().endswith('.docx'):
            file_path += '.docx'

        # 根据复选框状态构建替换内容
        replacements = {}

        # 单位名称（LETTERHEAD始终包含）
        replacements["LETTERHEAD"] = agency_name

        # 发文机关署名（AGENCY_NAME）根据复选框决定
        if self.includeAgencyAndDateCheckbox.isChecked():
            replacements["AGENCY_NAME"] = agency_name
        else:
            replacements["AGENCY_NAME"] = ""  # 清空占位符

        # 公文标题（根据复选框决定）
        if self.includeTitleCheckbox.isChecked():
            replacements["DOCUMENT_TITLE"] = document_title
        else:
            replacements["DOCUMENT_TITLE"] = ""  # 清空占位符

        # 主送单位（根据复选框决定）
        if self.includeAddresseeCheckbox.isChecked():
            replacements["ADDRESSEE"] = addressee
        else:
            replacements["ADDRESSEE"] = ""  # 清空占位符

        # 公文内容（始终包含）
        replacements["BODY"] = body

        # 日期（根据复选框决定）
        if self.includeAgencyAndDateCheckbox.isChecked():
            current_date = datetime.now()
            try:
                date_str = current_date.strftime("%Y年%-m月%-d日")
            except ValueError:
                date_str = current_date.strftime("%Y年%#m月%#d日")
            replacements["YYYY年MM月DD日"] = date_str
        else:
            replacements["YYYY年MM月DD日"] = ""  # 清空占位符

        # 生成文档
        try:
            success = self.word_processor.process_template(replacements, file_path)

            if success:
                self.showSuccessInfoBar(
                    self.tr(f"文档已生成: {os.path.basename(file_path)}"),
                    InfoBarPosition.TOP
                )
                self.documentGenerated.emit(file_path)

                # 询问是否打开文档
                self.askOpenDocument(file_path)
            else:
                self.showErrorInfoBar(
                    self.tr("文档生成失败，请检查模板文件"),
                    InfoBarPosition.TOP
                )

        except Exception as e:
            self.showErrorInfoBar(
                self.tr(f"文档生成出错: {str(e)}"),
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

    def showTemplateWarning(self):
        """显示模板文件警告"""
        template_path = WordTemplateProcessor.get_default_template_path()
        warning_text = self.tr(
            f"未找到模板文件:\\n{template_path}\\n\\n"
            "请确保小红头模板.docx文件已放置在正确位置。"
        )

        self.showWarningInfoBar(warning_text, InfoBarPosition.TOP)

    def showTemplateError(self):
        """显示模板文件错误"""
        template_path = WordTemplateProcessor.get_default_template_path()
        error_text = self.tr(
            f"模板文件不存在:\\n{template_path}\\n\\n"
            "无法生成文档，请检查模板文件。"
        )

        w = MessageBox(
            self.tr("模板文件错误"),
            error_text,
            self
        )
        w.exec()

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