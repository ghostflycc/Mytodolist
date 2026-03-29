"""
标签数据模型
"""
from dataclasses import dataclass, field, asdict
from typing import Dict, Any


@dataclass
class Tag:
    """标签数据模型"""

    id: int
    name: str
    color: str = "#007ACC"

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Tag':
        """从字典创建"""
        return cls(**data)
