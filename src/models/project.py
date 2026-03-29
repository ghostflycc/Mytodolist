"""
项目数据模型
"""
from dataclasses import dataclass, field, asdict
from typing import Dict, Any


@dataclass
class Project:
    """项目数据模型"""

    id: int
    name: str
    color: str = "#2196F3"

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Project':
        """从字典创建"""
        return cls(**data)
