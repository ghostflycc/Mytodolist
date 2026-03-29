# MyTodolist

一个简洁高效的桌面任务管理工具，支持日/周/月视图、周期任务等功能。

## 功能特性

- **多视图支持**：日视图、周视图、月视图、列表视图
- **周期任务**：支持每日、每周、每月的周期任务
- **任务管理**：创建、编辑、完成、删除任务
- **优先级设置**：高、中、低三个优先级
- **标签系统**：支持任务标签分类
- **项目管理**：将任务按项目分组
- **数据导出**：支持导出为 JSON 格式
- **数据备份**：自动备份和手动备份
- **本地存储**：使用 YAML 文件存储数据，无需数据库

## 安装

### 环境要求

- Python 3.11 或更高版本

### 安装步骤

1. 克隆或下载项目

2. 创建虚拟环境（推荐）

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```

3. 安装依赖

```bash
pip install -r requirements.txt
```

## 使用

### 启动应用

```bash
python src/main.py
```

### 基本操作

#### 创建任务

1. 点击侧边栏的「+ 新建任务」按钮
2. 填写任务标题、描述、截止日期等信息
3. 点击「保存」按钮

#### 编辑/完成/删除任务

每个任务卡片右侧都有操作按钮：
- **✓** - 完成任务
- **✏️** - 编辑任务
- **✕** - 删除任务

#### 视图切换

通过侧边栏的视图选项切换不同的视图：
- **日视图** - 查看当天的任务
- **周视图** - 查看本周的任务
- **月视图** - 查看本月的任务
- **列表视图** - 查看所有任务，支持搜索和筛选

#### 创建周期任务

1. 新建任务时，勾选「启用周期任务」
2. 选择周期频率（每日/每周/每月）
3. 设置截止日期后，系统会自动生成周期任务

## 数据存储

### 数据文件位置

数据默认存储在用户目录下的 `.mytodolist` 文件夹：

```
Windows: C:\Users\用户名\.mytodolist\
Linux/Mac: ~/.mytodolist/
```

### 数据文件结构

```
.mytodolist/
├── data/
│   ├── tasks.yaml       # 任务数据
│   ├── tags.yaml        # 标签数据
│   └── projects.yaml    # 项目数据
├── config/
│   └── settings.toml   # 应用配置
└── backup/              # 备份目录
```

### 数据备份

应用支持自动备份和手动备份：

- **自动备份**：根据配置自动创建备份（默认每7天）
- **手动备份**：通过菜单「文件」→「数据备份」创建备份
- **数据导出**：通过菜单「文件」→「数据导出」导出为 JSON 格式

## 快捷键

| 快捷键 | 功能 |
|--------|------|
| Ctrl+N | 新建任务 |
| Ctrl+Q | 退出应用 |

## 项目结构

```
MyTodolist/
├── src/
│   ├── main.py              # 应用入口
│   ├── config/              # 配置模块
│   │   ├── settings.py      # 配置管理
│   │   └── constants.py     # 常量定义
│   ├── models/              # 数据模型
│   │   ├── task.py          # 任务模型
│   │   ├── tag.py           # 标签模型
│   │   ├── project.py       # 项目模型
│   │   └── enums.py         # 枚举类型
│   ├── data/                # 数据层
│   │   ├── data_manager.py  # 数据管理器
│   │   ├── file_store.py    # 文件存储
│   │   └── cache.py         # 内存缓存
│   ├── services/            # 服务层
│   │   ├── task_service.py  # 任务服务
│   │   ├── recurring.py     # 周期任务服务
│   │   └── backup.py        # 备份服务
│   └── ui/                  # UI 层
│       ├── main_window.py   # 主窗口
│       ├── sidebar.py       # 侧边栏
│       ├── components/      # UI 组件
│       │   ├── task_card.py
│       │   └── task_dialog.py
│       └── views/           # 视图
│           ├── daily_view.py
│           ├── weekly_view.py
│           ├── monthly_view.py
│           └── list_view.py
├── requirements.txt         # 依赖包
├── README.md
└── .gitignore
```

## 开发

### 运行测试

```bash
python -m pytest tests/
```

### 代码格式化

```bash
black src/
```

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
