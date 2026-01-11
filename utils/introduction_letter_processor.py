# coding:utf-8
"""
介绍信生成处理器
用于生成介绍信文档和管理数据库
"""

import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import openpyxl as xlsx
import docx

from models.introduction_models import Department, IntroductionLetterRecord


class IntroductionLetterProcessor:
    """介绍信生成处理器"""

    def __init__(self):
        """初始化介绍信处理器"""
        # 获取应用数据目录
        local_app_data = os.environ.get('LOCALAPPDATA', '')
        if not local_app_data:
            local_app_data = os.path.join(os.path.expanduser('~'), 'AppData', 'Local')

        self.app_data_dir = Path(local_app_data) / 'springmorning-assistant'

        # 模板文件路径
        self.template_path = self.app_data_dir / '介绍信模板.docx'
        self.department_table_path = self.app_data_dir / '各部门值班次数表.xlsx'
        self.database_path = self.app_data_dir / 'introduction_letters.db'

        # 桌面目录
        self.desktop_dir = Path.home() / 'Desktop'

    def get_template_path(self) -> Path:
        """获取模板文件路径"""
        return self.template_path

    def get_department_table_path(self) -> Path:
        """获取部门表文件路径"""
        return self.department_table_path

    def get_database_path(self) -> Path:
        """获取数据库文件路径"""
        return self.database_path

    def check_template_exists(self) -> bool:
        """检查模板文件是否存在"""
        return self.template_path.exists()

    def check_department_table_exists(self) -> bool:
        """检查部门表文件是否存在"""
        return self.department_table_path.exists()

    def load_departments(self) -> List[Department]:
        """加载各部门值班次数表获取部门列表"""
        if not self.department_table_path.exists():
            raise FileNotFoundError(f"部门表文件不存在: {self.department_table_path}")

        wb = xlsx.load_workbook(self.department_table_path)
        ws = wb.active
        departments = []

        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                break
            departments.append(Department(name=row[0]))

        return departments

    @staticmethod
    def _replace_text_in_paragraph(paragraph, old_text: str, new_text: str) -> bool:
        """在Word段落中替换指定文本"""
        if old_text in paragraph.text:
            for run in paragraph.runs:
                if old_text in run.text:
                    run.text = run.text.replace(old_text, new_text)
                    return True
        return False

    @staticmethod
    def _number_to_chinese(num: int) -> str:
        """将数字转换为中文大写形式"""
        num_map = {
            '0': '零',
            '1': '壹',
            '2': '贰',
            '3': '叁',
            '4': '肆',
            '5': '伍',
            '6': '陆',
            '7': '柒',
            '8': '捌',
            '9': '玖'
        }
        unit_map = {
            1: '',
            10: '拾',
            100: '佰',
            1000: '仟',
            10000: '万'
        }

        num_str = str(num)
        result = []
        for i, c in enumerate(num_str):
            if c != '0':
                result.append(num_map[c])
                if len(num_str) - i - 1 > 0:
                    result.append(unit_map[10 ** (len(num_str) - i - 1)])
            else:
                # 只有当后面还有非零数字时才添加"零"
                if i > 0 and any(digit != '0' for digit in num_str[i:]):
                    # 避免连续添加多个"零"
                    if not result or result[-1] != num_map['0']:
                        result.append(num_map[c])
        return ''.join(result)

    def create_database_if_not_exists(self) -> None:
        """如果数据库不存在则创建"""
        if not self.database_path.exists():
            self._create_database()

    def _create_database(self) -> None:
        """初始化SQLite数据库并创建所需表"""
        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS letters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                number TEXT NOT NULL,
                department TEXT NOT NULL,
                applicant TEXT NOT NULL,
                approver TEXT NOT NULL,
                date TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    def save_to_database(self, department: str, applicant: str, approver: str) -> None:
        """保存新记录到数据库"""
        self.create_database_if_not_exists()

        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO letters (number, department, applicant, approver, date)
            VALUES (
                (SELECT IFNULL(MAX(CAST(number AS INTEGER)), 0) + 1 FROM letters),
                ?, ?, ?,
                datetime('now', 'localtime')
            )
        ''', (department, applicant, approver))
        conn.commit()
        conn.close()

    def get_next_number_range(self, count: int) -> range:
        """获取新记录的连续编号范围"""
        self.create_database_if_not_exists()

        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        cursor.execute("SELECT MAX(CAST(number AS INTEGER)) FROM letters")
        result = cursor.fetchone()
        conn.close()

        current_max = result[0] or 0
        return range(current_max + 1, current_max + count + 1)

    def generate_introduction_letter(self, number: int, department: str, applicant: str) -> Path:
        """生成介绍信文档

        返回:
            Path: 生成的文档路径
        """
        if not self.template_path.exists():
            raise FileNotFoundError(f"介绍信模板文件不存在: {self.template_path}")

        # 转换数字为中文大写
        chinese_number = self._number_to_chinese(number)

        # 加载模板文档
        document = docx.Document(self.template_path)

        # 准备替换内容
        today = datetime.now()
        replacements = {
            "nnnn": f"{number:04d}",  # 4位数字编号
            "NNNNNNNN": chinese_number,  # 中文大写编号
            "yyyy": str(today.year),  # 年
            "mm": str(today.month),  # 月
            "dd": str(today.day)  # 日
        }

        # 替换模板中的占位符
        for paragraph in document.paragraphs:
            for pattern, replacement in replacements.items():
                self._replace_text_in_paragraph(paragraph, pattern, replacement)

        # 创建输出目录
        output_dir = self.desktop_dir / "介绍信生成结果"
        if not output_dir.exists():
            output_dir.mkdir()

        # 生成输出文件名
        output_file = output_dir / f"{number:04d}-{department}-{applicant}.docx"
        document.save(output_file)

        return output_file

    def get_all_records(self) -> List[IntroductionLetterRecord]:
        """获取所有介绍信记录"""
        self.create_database_if_not_exists()

        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, number, department, applicant, approver, date
            FROM letters
            ORDER BY CAST(number AS INTEGER) DESC
        ''')

        records = []
        for row in cursor.fetchall():
            records.append(IntroductionLetterRecord(
                id=row[0],
                number=row[1],
                department=row[2],
                applicant=row[3],
                approver=row[4],
                date=row[5]
            ))

        conn.close()
        return records

    def delete_record(self, record_id: int) -> bool:
        """删除指定记录"""
        self.create_database_if_not_exists()

        try:
            conn = sqlite3.connect(self.database_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM letters WHERE id = ?', (record_id,))
            conn.commit()
            conn.close()
            return cursor.rowcount > 0
        except Exception:
            return False