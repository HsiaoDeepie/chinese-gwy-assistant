# coding:utf-8
"""
Word文档处理工具
用于读取和替换Word模板中的占位符
"""

import os
from datetime import datetime
from typing import Dict, Optional
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.run import Run


def set_fontstyle(run: Run, font_size: int, font_family: str, color: RGBColor = None) -> None:
    """设置字体样式，参考正确实现"""
    run.font.size = Pt(font_size)
    run.font.name = font_family
    run.element.rPr.rFonts.set(qn('w:eastAsia'), font_family)
    if color:
        run.font.color.rgb = color
    else:
        run.font.color.rgb = RGBColor(0, 0, 0)  # 默认黑色


# 尝试导入配置，如果失败则使用模拟配置
try:
    from app_config import cfg
    HAS_CONFIG = True
except ImportError:
    HAS_CONFIG = False
    # 模拟配置用于测试
    class MockConfig:
        def get(self, item):
            if hasattr(item, 'default'):
                return item.default
            return ""

    cfg = MockConfig()


class WordTemplateProcessor:
    """Word模板处理器"""

    def __init__(self, template_path: str = None):
        """
        初始化Word模板处理器

        Args:
            template_path: Word模板文件路径，如果为None则使用默认路径
        """
        if template_path is None:
            # 使用默认模板路径：%LOCALAPPDATA%/springmorning-assistant/小红头模板.docx
            local_app_data = os.environ.get('LOCALAPPDATA', '')
            if not local_app_data:
                local_app_data = os.path.join(os.path.expanduser('~'), 'AppData', 'Local')

            template_path = os.path.join(
                local_app_data,
                'springmorning-assistant',
                '小红头模板.docx'
            )

        self.template_path = template_path
        self.temp_dir = None

    def process_template(self, replacements: Dict[str, str], output_path: str) -> bool:
        """
        处理Word模板，替换占位符

        Args:
            replacements: 替换字典，键为占位符，值为替换内容
            output_path: 输出文件路径

        Returns:
            bool: 处理是否成功
        """
        try:
            # 检查模板文件是否存在
            if not os.path.exists(self.template_path):
                raise FileNotFoundError(f"模板文件不存在: {self.template_path}")

            # 使用python-docx加载文档
            doc = Document(self.template_path)

            # 遍历所有段落，替换占位符
            for paragraph in doc.paragraphs:
                self._replace_in_paragraph(paragraph, replacements)

            # 遍历所有表格，替换占位符
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        for paragraph in cell.paragraphs:
                            self._replace_in_paragraph(paragraph, replacements)

            # 保存文档
            doc.save(output_path)
            return True

        except Exception as e:
            print(f"处理Word模板时出错: {e}")
            return False

    def _replace_in_paragraph(self, paragraph, replacements: Dict[str, str]):
        """在段落中替换占位符，保持字体格式 - 在段落级别处理被分割的占位符"""
        # 获取完整的段落文本
        full_text = ''.join(run.text for run in paragraph.runs)
        if not full_text:
            return

        # 检查是否需要替换
        needs_replacement = False
        matched_placeholder = None

        for placeholder in replacements.keys():
            # 检查各种形式的占位符
            placeholder_variants = [
                placeholder,  # 原始形式
                f"{placeholder}:",  # 带英文冒号
                f"{placeholder}：",  # 带中文冒号
            ]

            for variant in placeholder_variants:
                if variant in full_text:
                    needs_replacement = True
                    matched_placeholder = placeholder
                    break

            if needs_replacement:
                break

        if not needs_replacement:
            return

        # 在段落级别执行替换
        new_full_text = full_text
        for placeholder, replacement in replacements.items():
            # 检查各种形式的占位符
            placeholder_variants = [
                placeholder,  # 原始形式
                f"{placeholder}:",  # 带英文冒号
                f"{placeholder}：",  # 带中文冒号
            ]

            for variant in placeholder_variants:
                if variant in new_full_text:
                    new_full_text = new_full_text.replace(variant, replacement)
                    break

        # 如果替换后文本为空，清空段落并返回
        if not new_full_text.strip():
            paragraph.clear()
            return

        # 如果文本没有变化，直接返回
        if new_full_text == full_text:
            return

        # 清空段落并重新添加文本
        paragraph.clear()

        # 根据占位符类型设置字体
        if matched_placeholder == "LETTERHEAD":
            # LETTERHEAD: 方正小标宋简体，红色，43号
            run = paragraph.add_run(new_full_text)
            set_fontstyle(run, font_size=43, font_family='方正小标宋简体', color=RGBColor(255, 0, 0))
        elif matched_placeholder == "AGENCY_NAME":
            # AGENCY_NAME: 仿宋_GB2312，黑色，16号
            run = paragraph.add_run(new_full_text)
            set_fontstyle(run, font_size=16, font_family='仿宋_GB2312')
        elif matched_placeholder == "DOCUMENT_TITLE":
            # DOCUMENT_TITLE: 方正小标宋简体，黑色，小二号(22号)
            run = paragraph.add_run(new_full_text)
            set_fontstyle(run, font_size=22, font_family='方正小标宋简体')
        elif matched_placeholder == "ADDRESSEE":
            # ADDRESSEE: 仿宋_GB2312，黑色，16号
            run = paragraph.add_run(new_full_text)
            set_fontstyle(run, font_size=16, font_family='仿宋_GB2312')
        elif matched_placeholder == "BODY":
            # BODY: 仿宋_GB2312，黑色，16号
            run = paragraph.add_run(new_full_text)
            set_fontstyle(run, font_size=16, font_family='仿宋_GB2312')
        elif matched_placeholder == "YYYY年MM月DD日":
            # 日期: 仿宋_GB2312，黑色，16号
            run = paragraph.add_run(new_full_text)
            set_fontstyle(run, font_size=16, font_family='仿宋_GB2312')
        else:
            # 默认情况
            paragraph.add_run(new_full_text)

    def generate_consultation_response(self,
                                     document_title: str,
                                     addressee: str,
                                     body: str,
                                     output_path: str) -> bool:
        """
        生成征求意见复函

        Args:
            document_title: 公文标题
            addressee: 主送单位
            body: 公文内容
            output_path: 输出文件路径

        Returns:
            bool: 生成是否成功
        """
        # 获取配置的单位名称
        agency_name = cfg.get(cfg.agencyName)
        if not agency_name:
            agency_name = "请配置单位名称"

        # 获取当前日期（去掉0占位）
        current_date = datetime.now()
        # 使用%-m和%-d去掉前导零（Windows可能需要使用#）
        try:
            date_str = current_date.strftime("%Y年%-m月%-d日")
        except ValueError:
            # Windows系统可能需要使用#代替-
            date_str = current_date.strftime("%Y年%#m月%#d日")

        # 准备替换内容
        replacements = {
            "LETTERHEAD": agency_name,  # 单位名称（方正小标宋简体字体）
            "DOCUMENT_TITLE": document_title,
            "ADDRESSEE": addressee,
            "BODY": body,
            "AGENCY_NAME": agency_name,  # 正文中的单位名称
            "YYYY年MM月DD日": date_str
        }

        return self.process_template(replacements, output_path)

    @staticmethod
    def get_default_template_path() -> str:
        """获取默认模板路径"""
        local_app_data = os.environ.get('LOCALAPPDATA', '')
        if not local_app_data:
            local_app_data = os.path.join(os.path.expanduser('~'), 'AppData', 'Local')

        return os.path.join(
            local_app_data,
            'springmorning-assistant',
            '小红头模板.docx'
        )

    @staticmethod
    def check_template_exists() -> bool:
        """检查模板文件是否存在"""
        template_path = WordTemplateProcessor.get_default_template_path()
        return os.path.exists(template_path)