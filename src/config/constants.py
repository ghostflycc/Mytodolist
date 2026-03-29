"""
常量定义
"""

# 默认配置
DEFAULT_APP_NAME = "MyTodolist"
DEFAULT_VERSION = "1.0.0"
DEFAULT_WINDOW_WIDTH = 1200
DEFAULT_WINDOW_HEIGHT = 800

# 数据目录
DATA_DIR_NAME = ".mytodolist"
DATA_SUBDIR = "data"
CONFIG_SUBDIR = "config"
BACKUP_SUBDIR = "backup"

# 数据文件名
TASKS_FILE = "tasks.yaml"
TAGS_FILE = "tags.yaml"
PROJECTS_FILE = "projects.yaml"
SETTINGS_FILE = "settings.toml"

# 任务状态
STATUS_PENDING = "pending"
STATUS_IN_PROGRESS = "in_progress"
STATUS_COMPLETED = "completed"
STATUS_CANCELLED = "cancelled"

STATUS_LABELS = {
    STATUS_PENDING: "待办",
    STATUS_IN_PROGRESS: "进行中",
    STATUS_COMPLETED: "已完成",
    STATUS_CANCELLED: "已取消"
}

STATUS_COLORS = {
    STATUS_PENDING: "#FFA500",      # 橙色
    STATUS_IN_PROGRESS: "#007ACC",  # 蓝色
    STATUS_COMPLETED: "#4CAF50",   # 绿色
    STATUS_CANCELLED: "#9E9E9E"    # 灰色
}

# 优先级
PRIORITY_LOW = "low"
PRIORITY_MEDIUM = "medium"
PRIORITY_HIGH = "high"

PRIORITY_LABELS = {
    PRIORITY_LOW: "低",
    PRIORITY_MEDIUM: "中",
    PRIORITY_HIGH: "高"
}

PRIORITY_COLORS = {
    PRIORITY_LOW: "#4CAF50",        # 绿色
    PRIORITY_MEDIUM: "#FF9800",     # 橙色
    PRIORITY_HIGH: "#F44336"        # 红色
}

# 周期频率
FREQUENCY_DAILY = "daily"
FREQUENCY_WEEKLY = "weekly"
FREQUENCY_MONTHLY = "monthly"

FREQUENCY_LABELS = {
    FREQUENCY_DAILY: "每日",
    FREQUENCY_WEEKLY: "每周",
    FREQUENCY_MONTHLY: "每月"
}

# 视图类型
VIEW_DAILY = "daily"
VIEW_WEEKLY = "weekly"
VIEW_MONTHLY = "monthly"
VIEW_LIST = "list"

VIEW_LABELS = {
    VIEW_DAILY: "日视图",
    VIEW_WEEKLY: "周视图",
    VIEW_MONTHLY: "月视图",
    VIEW_LIST: "列表"
}

# 主题
THEME_LIGHT = "light"
THEME_DARK = "dark"
THEME_SYSTEM = "system"

# 日期格式
DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M"
DATETIME_FORMAT = "%Y-%m-%dT%H:%M:%S"

# 备份设置
DEFAULT_AUTO_BACKUP_DAYS = 7
DEFAULT_MAX_BACKUPS = 10

# 提醒设置
DEFAULT_ADVANCE_MINUTES = 30
