# coding: utf-8
"""
身份证验证工具模块
依据国家标准 GB 11643-1999《公民身份号码》进行验证
"""

import datetime
from typing import Dict, Optional, Tuple, List
from dataclasses import dataclass


@dataclass
class IDCardInfo:
    """身份证信息"""
    id_number: str
    is_valid: bool
    gender: str = ""
    birthday: str = ""
    age: int = 0
    address_code: str = ""
    address_name: str = ""


class IDCardValidator:
    """身份证验证器"""

    # 校验位权重
    WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]

    # 校验位对应关系
    CHECK_CODES = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']

    # 地区码映射（简化版，实际应使用完整的地区码表）
    AREA_CODES = {
        '110000': '北京市',
        '120000': '天津市',
        '130000': '河北省',
        '140000': '山西省',
        '150000': '内蒙古自治区',
        '210000': '辽宁省',
        '220000': '吉林省',
        '230000': '黑龙江省',
        '310000': '上海市',
        '320000': '江苏省',
        '330000': '浙江省',
        '340000': '安徽省',
        '350000': '福建省',
        '360000': '江西省',
        '370000': '山东省',
        '410000': '河南省',
        '420000': '湖北省',
        '430000': '湖南省',
        '440000': '广东省',
        '450000': '广西壮族自治区',
        '460000': '海南省',
        '500000': '重庆市',
        '510000': '四川省',
        '520000': '贵州省',
        '530000': '云南省',
        '540000': '西藏自治区',
        '610000': '陕西省',
        '620000': '甘肃省',
        '630000': '青海省',
        '640000': '宁夏回族自治区',
        '650000': '新疆维吾尔自治区',
        # '710000': '台湾省',
        '810000': '香港特别行政区',
        '820000': '澳门特别行政区',
        '830000': '台湾省',
    }

    @staticmethod
    def validate_id_number(id_number: str) -> IDCardInfo:
        """
        验证身份证号码（按照OJ题要求）
        只检查前17位是否全为数字且校验位计算准确

        Args:
            id_number: 身份证号码

        Returns:
            IDCardInfo: 身份证信息
        """
        # 清理输入
        id_number = str(id_number).strip().upper()

        # 创建基本信息对象
        info = IDCardInfo(id_number=id_number, is_valid=False)

        # 基本长度验证
        if len(id_number) != 18:
            return info

        # 检查前17位是否全为数字
        for i in range(17):
            if not id_number[i].isdigit():
                return info

        # 验证校验位
        if not IDCardValidator._validate_check_code(id_number):
            return info

        # 所有验证通过
        info.is_valid = True

        # 提取各部分信息（即使验证通过也提取，用于显示）
        address_code = id_number[0:6]
        birth_date_str = id_number[6:14]
        sequence_code = id_number[14:17]

        # 设置地址信息（使用前6位）
        info.address_code = address_code
        # 尝试获取省份信息（前2位）
        province_code = address_code[0:2]
        province_name = IDCardValidator._get_province_name(province_code)
        info.address_name = province_name if province_name else f"地区码: {address_code}"

        # 尝试解析生日
        try:
            birth_date = datetime.datetime.strptime(birth_date_str, '%Y%m%d')
            info.birthday = f"{birth_date.year:04d}{birth_date.month:02d}{birth_date.day:02d}"

            # 计算年龄
            today = datetime.datetime.now()
            age = today.year - birth_date.year
            if (today.month, today.day) < (birth_date.month, birth_date.day):
                age -= 1
            info.age = age
        except ValueError:
            # 如果日期格式无效，只显示原始字符串
            info.birthday = birth_date_str
            info.age = 0

        # 设置性别（顺序码奇数为男，偶数为女）
        try:
            sequence_num = int(sequence_code)
            info.gender = "男" if sequence_num % 2 == 1 else "女"
        except ValueError:
            info.gender = "未知"

        return info

    @staticmethod
    def _validate_check_code(id_number: str) -> bool:
        """验证校验位"""
        try:
            # 计算加权和
            weighted_sum = 0
            for i in range(17):
                weighted_sum += int(id_number[i]) * IDCardValidator.WEIGHTS[i]

            # 计算校验位
            mod_value = weighted_sum % 11
            expected_check_code = IDCardValidator.CHECK_CODES[mod_value]

            return id_number[17] == expected_check_code
        except (ValueError, IndexError):
            return False

    @staticmethod
    def _get_province_name(province_code: str) -> str:
        """根据前2位地区码获取省份名称"""
        province_mapping = {
            '11': '北京市',
            '12': '天津市',
            '13': '河北省',
            '14': '山西省',
            '15': '内蒙古自治区',
            '21': '辽宁省',
            '22': '吉林省',
            '23': '黑龙江省',
            '31': '上海市',
            '32': '江苏省',
            '33': '浙江省',
            '34': '安徽省',
            '35': '福建省',
            '36': '江西省',
            '37': '山东省',
            '41': '河南省',
            '42': '湖北省',
            '43': '湖南省',
            '44': '广东省',
            '45': '广西壮族自治区',
            '46': '海南省',
            '50': '重庆市',
            '51': '四川省',
            '52': '贵州省',
            '53': '云南省',
            '54': '西藏自治区',
            '61': '陕西省',
            '62': '甘肃省',
            '63': '青海省',
            '64': '宁夏回族自治区',
            '65': '新疆维吾尔自治区',
            '71': '台湾省',
            '81': '香港特别行政区',
            '82': '澳门特别行政区'
        }
        return province_mapping.get(province_code, "")

    @staticmethod
    def generate_valid_id_number() -> str:
        """
        生成一个合法的身份证号码

        Returns:
            str: 合法的身份证号码
        """
        import random

        # 随机选择一个省份码（前2位）
        province_mapping = {
            '11': '北京市', '12': '天津市', '13': '河北省', '14': '山西省', '15': '内蒙古自治区',
            '21': '辽宁省', '22': '吉林省', '23': '黑龙江省', '31': '上海市', '32': '江苏省',
            '33': '浙江省', '34': '安徽省', '35': '福建省', '36': '江西省', '37': '山东省',
            '41': '河南省', '42': '湖北省', '43': '湖南省', '44': '广东省', '45': '广西壮族自治区',
            '46': '海南省', '50': '重庆市', '51': '四川省', '52': '贵州省', '53': '云南省',
            '54': '西藏自治区', '61': '陕西省', '62': '甘肃省', '63': '青海省', '64': '宁夏回族自治区',
            '65': '新疆维吾尔自治区', '71': '台湾省', '81': '香港特别行政区', '82': '澳门特别行政区'
        }
        province_codes = list(province_mapping.keys())
        province_code = random.choice(province_codes)

        # 生成完整的6位地区码（省份码 + 随机4位数字）
        city_county_code = f"{random.randint(0, 9999):04d}"
        address_code = province_code + city_county_code

        # 生成一个出生日期（年份范围1900-当前年份）
        current_year = datetime.datetime.now().year
        year = random.randint(1900, current_year - 1)
        month = random.randint(1, 12)

        # 处理不同月份的天数
        if month in [1, 3, 5, 7, 8, 10, 12]:
            day = random.randint(1, 31)
        elif month in [4, 6, 9, 11]:
            day = random.randint(1, 30)
        else:  # 2月
            # 简单处理闰年
            if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
                day = random.randint(1, 29)
            else:
                day = random.randint(1, 28)

        birth_date_str = f"{year:04d}{month:02d}{day:02d}"

        # 生成顺序码（3位）
        sequence_code = f"{random.randint(0, 999):03d}"

        # 生成前17位
        first_17 = address_code + birth_date_str + sequence_code

        # 计算校验位
        weighted_sum = 0
        for i in range(17):
            weighted_sum += int(first_17[i]) * IDCardValidator.WEIGHTS[i]

        mod_value = weighted_sum % 11
        check_code = IDCardValidator.CHECK_CODES[mod_value]

        return first_17 + check_code

    @staticmethod
    def generate_multiple_valid_id_numbers(count: int = 5) -> List[str]:
        """
        生成多个合法的身份证号码

        Args:
            count: 生成数量，默认5个

        Returns:
            List[str]: 合法的身份证号码列表
        """
        return [IDCardValidator.generate_valid_id_number() for _ in range(count)]

    @staticmethod
    def validate_multiple_id_numbers(id_numbers: List[str]) -> List[IDCardInfo]:
        """
        批量验证身份证号码

        Args:
            id_numbers: 身份证号码列表

        Returns:
            List[IDCardInfo]: 验证结果列表
        """
        results = []
        for id_number in id_numbers:
            if id_number.strip():  # 忽略空行
                results.append(IDCardValidator.validate_id_number(id_number))
        return results