"""
配置管理模块
"""
import os
import json
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field, asdict
from .constants import *


@dataclass
class WindowSettings:
    """窗口配置"""
    width: int = DEFAULT_WINDOW_WIDTH
    height: int = DEFAULT_WINDOW_HEIGHT
    remember_position: bool = True
    x: Optional[int] = None
    y: Optional[int] = None

    def save_geometry(self, geometry: str) -> None:
        """保存窗口几何信息"""
        # geometry 格式: "widthxheight+x+y"
        parts = geometry.split("+")
        size = parts[0].split("x")
        self.width = int(size[0])
        self.height = int(size[1])
        if len(parts) > 1:
            self.x = int(parts[1])
        if len(parts) > 2:
            self.y = int(parts[2])

    def get_geometry(self) -> str:
        """获取窗口几何信息"""
        pos = ""
        if self.x is not None and self.y is not None:
            pos = f"+{self.x}+{self.y}"
        return f"{self.width}x{self.height}{pos}"


@dataclass
class DisplaySettings:
    """显示配置"""
    theme: str = THEME_LIGHT
    default_view: str = VIEW_DAILY


@dataclass
class ReminderSettings:
    """提醒配置"""
    enabled: bool = True
    advance_minutes: int = DEFAULT_ADVANCE_MINUTES


@dataclass
class BackupSettings:
    """备份配置"""
    enabled: bool = True
    auto_backup_days: int = DEFAULT_AUTO_BACKUP_DAYS
    max_backups: int = DEFAULT_MAX_BACKUPS


@dataclass
class Config:
    """应用配置"""

    # 应用信息
    name: str = DEFAULT_APP_NAME
    version: str = DEFAULT_VERSION
    data_path: str = ""

    # 子配置
    window: WindowSettings = field(default_factory=WindowSettings)
    display: DisplaySettings = field(default_factory=DisplaySettings)
    reminder: ReminderSettings = field(default_factory=ReminderSettings)
    backup: BackupSettings = field(default_factory=BackupSettings)

    # 内部状态
    _config_dir: Optional[Path] = None
    _data_dir: Optional[Path] = None

    def __post_init__(self):
        """初始化后处理"""
        if isinstance(self.window, dict):
            self.window = WindowSettings(**self.window)
        if isinstance(self.display, dict):
            self.display = DisplaySettings(**self.display)
        if isinstance(self.reminder, dict):
            self.reminder = ReminderSettings(**self.reminder)
        if isinstance(self.backup, dict):
            self.backup = BackupSettings(**self.backup)

    @property
    def config_dir(self) -> Path:
        """配置目录"""
        if self._config_dir is None:
            base_path = Path(self.data_path) if self.data_path else Path.home()
            self._config_dir = base_path / DATA_DIR_NAME / CONFIG_SUBDIR
            self._config_dir.mkdir(parents=True, exist_ok=True)
        return self._config_dir

    @property
    def data_dir(self) -> Path:
        """数据目录"""
        if self._data_dir is None:
            base_path = Path(self.data_path) if self.data_path else Path.home()
            self._data_dir = base_path / DATA_DIR_NAME / DATA_SUBDIR
            self._data_dir.mkdir(parents=True, exist_ok=True)
        return self._data_dir

    @property
    def backup_dir(self) -> Path:
        """备份目录"""
        base_path = Path(self.data_path) if self.data_path else Path.home()
        backup_dir = base_path / DATA_DIR_NAME / BACKUP_SUBDIR
        backup_dir.mkdir(parents=True, exist_ok=True)
        return backup_dir

    @classmethod
    def load(cls, config_path: Optional[str] = None) -> 'Config':
        """
        加载配置文件

        Args:
            config_path: 配置文件路径，None 则使用默认路径

        Returns:
            Config 实例
        """
        config = cls()

        if config_path:
            config_path = Path(config_path)
        else:
            config_path = config.config_dir / SETTINGS_FILE

        if config_path.exists():
            try:
                import tomli
                with open(config_path, "rb") as f:
                    data = tomli.load(f)
                    for key, value in data.items():
                        if hasattr(config, key) and key not in ["_config_dir", "_data_dir"]:
                            setattr(config, key, value)
            except (ImportError, FileNotFoundError, Exception):
                # tomli 不可用或读取失败，使用默认配置
                pass

        return config

    def save(self) -> None:
        """保存配置文件"""
        config_path = self.config_dir / SETTINGS_FILE

        try:
            import tomli_w
            data = asdict(self)
            # 移除内部字段
            data.pop("_config_dir", None)
            data.pop("_data_dir", None)
            with open(config_path, "wb") as f:
                tomli_w.dump(data, f)
        except ImportError:
            # tomli_w 不可用，保存为 JSON
            data = asdict(self)
            data.pop("_config_dir", None)
            data.pop("_data_dir", None)
            with open(config_path.with_suffix(".json"), "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置失败: {e}")

    def save_window_state(self, geometry: str) -> None:
        """保存窗口状态"""
        self.window.save_geometry(geometry)
        self.save()
