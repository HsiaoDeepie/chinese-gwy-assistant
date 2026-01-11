# coding:utf-8
"""
介绍信相关数据模型
"""

from dataclasses import dataclass


@dataclass
class Department:
    """部门数据模型"""
    name: str


@dataclass
class IntroductionLetterRecord:
    """介绍信记录模型"""
    id: int
    number: str
    department: str
    applicant: str
    approver: str
    date: str