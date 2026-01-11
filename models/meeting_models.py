# coding:utf-8
"""
会议相关数据模型
"""

from dataclasses import dataclass
from typing import List


@dataclass
class MeetingLeaderModel:
    """参会领导模型"""
    姓名: str
    职务: str
    手机号: str


@dataclass
class DepartmentModel:
    """部门模型"""
    部门名: str


@dataclass
class DutyLeaderModel:
    """带班领导模型"""
    姓名: str
    职务: str
    办公电话: str
    手机号: str


@dataclass
class DutyDepartmentModel:
    """值班部门模型"""
    部门名称: str
    部门总人数: int
    实际值班次数: int


@dataclass
class DutyInfoModel:
    """值班信息模型"""
    值班日期: str
    带班领导: DutyLeaderModel
    部门名称: str
    是否白班: bool

    @property
    def 值班星期(self) -> str:
        """获取中文星期几"""
        chinese_week = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
        # 这里需要根据日期计算星期，暂时返回空字符串
        return ""