from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget

from qfluentwidgets import (
    SubtitleLabel,
    setFont,
    PrimaryPushButton,
    LineEdit,
    SpinBox,
    ComboBox,
    Flyout,
    InfoBarIcon,
    FlyoutAnimationType,
    SingleDirectionScrollArea,
)

from utils.introduction_letter_processor import IntroductionLetterProcessor


# Constants for UI configuration
class UIConstants:
    """UI configuration constants"""
    TITLE_FONT_SIZE = 24
    SUBTITLE_FONT_SIZE = 18
    LABEL_FONT_SIZE = 16
    BUTTON_FONT_SIZE = 16
    LAYOUT_MARGINS = (40, 30, 40, 20)
    LAYOUT_SPACING = 15


class IntroLetterWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setObjectName("IntroLetter")
        self.processor = IntroductionLetterProcessor()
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
        self.titleLabel = SubtitleLabel("介绍信生成")
        setFont(self.titleLabel, UIConstants.TITLE_FONT_SIZE)

        # 份数输入
        self.h1Layout = QHBoxLayout()
        self.countLabel = SubtitleLabel("份数:        ")
        setFont(self.countLabel, UIConstants.LABEL_FONT_SIZE)
        self.countInput = SpinBox()
        self.countInput.setValue(0)
        self.h1Layout.addWidget(self.countLabel)
        self.h1Layout.addWidget(self.countInput, stretch=1)
        self.h1Layout.setContentsMargins(0, 20, 0, 0)

        # 申请部门选择
        self.h2Layout = QHBoxLayout()
        self.departmentLabel = SubtitleLabel("申请部门: ")
        setFont(self.departmentLabel, UIConstants.LABEL_FONT_SIZE)
        self.departmentInput = ComboBox()
        self.init_combobox()
        self.h2Layout.addWidget(self.departmentLabel)
        self.h2Layout.addWidget(self.departmentInput, stretch=1)

        # 申请人输入
        self.h3Layout = QHBoxLayout()
        self.applicantLabel = SubtitleLabel("申请人:    ")
        setFont(self.applicantLabel, UIConstants.LABEL_FONT_SIZE)
        self.applicantInput = LineEdit()
        self.h3Layout.addWidget(self.applicantLabel)
        self.h3Layout.addWidget(self.applicantInput)

        # 批准人输入
        self.h4Layout = QHBoxLayout()
        self.approverLabel = SubtitleLabel("批准人:    ")
        setFont(self.approverLabel, UIConstants.LABEL_FONT_SIZE)
        self.approverInput = LineEdit()
        self.h4Layout.addWidget(self.approverLabel)
        self.h4Layout.addWidget(self.approverInput)

        # 生成按钮
        self.generateButton = PrimaryPushButton("生成介绍信")
        setFont(self.generateButton, UIConstants.BUTTON_FONT_SIZE)

        # Add all widgets to scroll layout
        self.scrollLayout.addWidget(self.titleLabel)
        self.scrollLayout.addLayout(self.h1Layout)
        self.scrollLayout.addLayout(self.h2Layout)
        self.scrollLayout.addLayout(self.h3Layout)
        self.scrollLayout.addLayout(self.h4Layout)
        self.scrollLayout.addWidget(self.generateButton)
        self.scrollLayout.addStretch(1)

        # Set scroll content
        self.scrollArea.setWidget(self.scrollContent)

        # Enable transparent background (must be called after setWidget)
        self.scrollArea.enableTransparentBackground()

        # Add scroll area to main layout
        self.globalLayout.addWidget(self.scrollArea)

        # Connect button signal
        self.generateButton.clicked.connect(self.generate_introduction_letter)

    def init_combobox(self):
        """初始化部门下拉框"""
        try:
            departments = self.processor.load_departments()
            for dept in departments:
                self.departmentInput.addItem(dept.name)
        except Exception as e:
            # 如果加载失败，添加一个默认选项
            self.departmentInput.addItem("请检查部门表文件")
            print(f"加载部门列表失败: {e}")

    def generate_introduction_letter(self):
        """生成介绍信"""
        try:
            # 检查模板文件是否存在
            if not self.processor.check_template_exists():
                raise FileNotFoundError(f"介绍信模板文件不存在: {self.processor.get_template_path()}")

            count = self.countInput.value()
            department = self.departmentInput.text()
            applicant = self.applicantInput.text()
            approver = self.approverInput.text()

            # 验证输入
            if count <= 0:
                raise ValueError("份数必须大于0")
            if not department or department == "请检查部门表文件":
                raise ValueError("请选择有效的申请部门")
            if not applicant:
                raise ValueError("请输入申请人姓名")
            if not approver:
                raise ValueError("请输入批准人姓名")

            # 获取编号范围并生成介绍信
            number_range = self.processor.get_next_number_range(count)
            for number in number_range:
                # 生成介绍信文档
                output_path = self.processor.generate_introduction_letter(number, department, applicant)
                # 保存到数据库
                self.processor.save_to_database(department, applicant, approver)
                print(f"已生成介绍信: {output_path}")

            Flyout.create(
                icon=InfoBarIcon.SUCCESS,
                title='创建成功',
                content=f"已成功生成{count}份介绍信",
                target=self.generateButton,
                parent=self,
                isClosable=True,
                aniType=FlyoutAnimationType.PULL_UP
            )
        except Exception as e:
            Flyout.create(
                icon=InfoBarIcon.ERROR,
                title='创建失败',
                content=str(e),
                target=self.generateButton,
                parent=self,
                isClosable=True,
                aniType=FlyoutAnimationType.PULL_UP
            )
