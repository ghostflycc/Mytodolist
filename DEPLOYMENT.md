# MyTodolist 项目使用与部署文档

## 一、项目概述

MyTodolist 是一个基于 Python + Tkinter 的桌面任务管理应用，支持日/周/月视图、周期任务、标签管理等功能。数据以 YAML 格式存储在本地，无需数据库。

### 技术栈

| 技术 | 说明 |
|------|------|
| GUI | Tkinter (Python 标准库) |
| 数据存储 | YAML 文件 |
| 依赖 | PyYAML >= 6.0.1 |

---

## 二、环境要求

### 必需环境

- **Python 3.11 或更高版本**

### 推荐工具

- 虚拟环境: venv (Python 内置)
- 打包工具: PyInstaller (用于打包成 EXE)

---

## 三、快速开始

### 1. 安装依赖

```bash
# 进入项目目录
cd MyTodolist

# 创建并激活虚拟环境（推荐）
python -m venv .venv

# Windows 激活
.venv\Scripts\activate

# Linux/Mac 激活
source .venv/bin/activate

# 安装依赖包
pip install -r requirements.txt
```

### 2. 运行应用

```bash
python src/main.py
```

### 3. 首次运行

首次运行时，应用会自动创建数据目录结构：
```
~/.mytodolist/
├── data/
│   ├── tasks.yaml       # 任务数据
│   ├── tags.yaml        # 标签数据
│   └── projects.yaml    # 项目数据
├── config/
│   └── settings.toml    # 应用配置
└── backup/              # 备份目录
```

Windows 上的路径是：`C:\Users\用户名\.mytodolist\`

---

## 四、功能使用指南

### 4.1 创建任务

1. 点击侧边栏「+ 新建任务」按钮
2. 填写必填项「标题」
3. 可选设置：
   - 描述：任务详细说明
   - 优先级：高/中/低
   - 截止日期和时间
   - 标签：用逗号分隔多个标签
   - 项目：选择所属项目
   - 周期任务：勾选后设置重复频率

### 4.2 任务操作

| 操作 | 说明 |
|------|------|
| 完成 | 点击任务卡片右侧的 ✓ 按钮 |
| 编辑 | 点击 ✏️ 按钮修改任务信息 |
| 删除 | 点击 ✕ 按钮删除任务（需确认） |

### 4.3 视图切换

- **日视图**：查看特定日期的任务，可前后切换日期
- **周视图**：查看整周任务，按日期分组显示
- **月视图**：日历形式，点击日期查看当天任务
- **列表视图**：显示所有任务，支持搜索和筛选

### 4.4 筛选与搜索

在列表视图中：
- 按状态筛选：待办/进行中/已完成
- 按优先级筛选：高/中/低
- 关键词搜索：在标题和描述中查找

### 4.5 周期任务

创建周期任务步骤：
1. 新建任务时勾选「启用周期任务」
2. 选择频率：
   - 每日：每天生成
   - 每周：每周指定星期几生成
   - 每月：每月指定日期生成
3. 系统会在下次启动时自动生成新任务

### 4.6 数据备份

#### 手动备份
- 菜单「文件」→「数据备份」

#### 数据导出
- 菜单「文件」→「数据导出」
- 导出为 JSON 格式，便于数据迁移

#### 自动备份
- 默认每 7 天自动备份一次
- 最多保留 10 个备份
- 在 `settings.toml` 中可配置

### 4.7 快捷键

| 快捷键 | 功能 |
|--------|------|
| Ctrl+N | 新建任务 |
| Ctrl+Q | 退出应用 |

---

## 五、部署方式

### 方式一：直接运行（开发/个人使用）

```bash
# 激活虚拟环境后
python src/main.py
```

### 方式二：打包成 EXE（分发）

#### 5.1 安装 PyInstaller

```bash
pip install pyinstaller
```

#### 5.2 打包命令

```bash
# 单文件打包（推荐）
pyinstaller --onefile --windowed --name MyTodolist src/main.py

# 目录打包（启动更快，但文件更多）
pyinstaller --windowed --name MyTodolist src/main.py
```

参数说明：
- `--onefile`: 打包成单个 EXE 文件
- `--windowed`: 无控制台窗口
- `--name`: 指定输出文件名

#### 5.3 打包后位置

打包成功后，EXE 文件位于：
```
dist/MyTodolist.exe
```

#### 5.4 分发给他人

将 `dist/MyTodolist.exe` 复制给目标用户即可运行，无需安装 Python。

### 方式三：创建快捷方式（Windows）

```powershell
# 创建桌面快捷方式
$WshShell = New-Object -comObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("$Home\Desktop\MyTodolist.lnk")
$Shortcut.TargetPath = "pythonw.exe"
$Shortcut.Arguments = "C:\Users\用户名\Desktop\MyTodolist\src\main.py"
$Shortcut.WorkingDirectory = "C:\Users\用户名\Desktop\MyTodolist"
$Shortcut.Save()
```

---

## 六、数据迁移

### 6.1 数据导出

```bash
# 在应用中选择「文件」→「数据导出」
# 或手动复制 ~/.mytodolist/data/ 目录
```

### 6.2 数据恢复

```bash
# 将备份的 YAML 文件复制到 ~/.mytodolist/data/ 目录
# 重新启动应用即可
```

### 6.3 跨设备迁移

1. 在源设备上导出数据为 JSON
2. 将 JSON 文件复制到目标设备
3. 在目标设备上导入 JSON 文件

---

## 七、配置说明

配置文件位置：`~/.mytodolist/config/settings.toml`

```toml
[app]
name = "MyTodolist"
version = "1.0.0"

[window]
width = 1200
height = 800
remember_position = true

[display]
theme = "light"  # light, dark, system
default_view = "daily"

[backup]
enabled = true
auto_backup_days = 7
max_backups = 10
```

修改配置后重启应用生效。

---

## 八、故障排查

### 问题 1：启动时报缺少依赖

**解决**：
```bash
pip install -r requirements.txt
```

### 问题 2：数据没有保存

**原因**：应用正常关闭时才会保存数据

**解决**：
- 确保正常关闭应用（点击关闭按钮，不要直接杀进程）
- 定期使用「文件」→「数据备份」手动备份

### 问题 3：周期任务没有生成

**原因**：周期任务在应用启动时检查并生成

**解决**：
- 重启应用
- 检查任务的 `next_run` 日期是否已到

### 问题 4：界面显示异常

**原因**：字体或主题设置问题

**解决**：
- 删除 `settings.toml` 重新生成默认配置
- 检查系统是否安装微软雅黑字体

---

## 九、开发与扩展

### 9.1 添加新功能

1. **数据模型**：在 `src/models/` 中修改或添加模型
2. **业务逻辑**：在 `src/services/` 中添加服务
3. **UI 组件**：在 `src/ui/components/` 中添加组件
4. **视图**：在 `src/ui/views/` 中添加视图
5. **主窗口**：在 `src/ui/main_window.py` 中整合

### 9.2 调试模式

```bash
# 查看控制台输出（用于调试）
python src/main.py
# 或修改 main.py 中的 windowed 参数
```

---

## 十、文件清单

```
MyTodolist/
├── src/
│   ├── main.py                  # 应用入口
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py          # 配置管理
│   │   └── constants.py         # 常量定义
│   ├── models/
│   │   ├── __init__.py
│   │   ├── task.py              # 任务模型
│   │   ├── tag.py               # 标签模型
│   │   ├── project.py           # 项目模型
│   │   └── enums.py             # 枚举类型
│   ├── data/
│   │   ├── __init__.py
│   │   ├── data_manager.py      # 数据管理器
│   │   ├── file_store.py        # YAML 文件读写
│   │   └── cache.py             # 内存缓存
│   ├── services/
│   │   ├── __init__.py
│   │   ├── task_service.py      # 任务服务
│   │   ├── recurring.py         # 周期任务处理
│   │   └── backup.py            # 备份服务
│   └── ui/
│       ├── __init__.py
│       ├── main_window.py       # 主窗口
│       ├── sidebar.py           # 侧边栏
│       ├── components/
│       │   ├── __init__.py
│       │   ├── task_card.py     # 任务卡片
│       │   └── task_dialog.py   # 任务对话框
│       └── views/
│           ├── __init__.py
│           ├── daily_view.py    # 日视图
│           ├── weekly_view.py    # 周视图
│           ├── monthly_view.py  # 月视图
│           └── list_view.py     # 列表视图
├── requirements.txt              # 依赖包
├── README.md                    # 项目说明
├── CLAUDE.md                    # AI 开发指南
├── DEPLOYMENT.md                # 本文档
└── .gitignore                   # Git 忽略文件
```

---

## 十一、常见问题 FAQ

**Q: 可以在多台电脑上同步数据吗？**
A: 目前不支持云同步。可以通过导出/导入 JSON 文件手动迁移数据。

**Q: 支持移动端吗？**
A: 目前仅支持桌面端（Windows/Linux/Mac）。

**Q: 数据安全吗？**
A: 数据存储在本地，仅您自己可访问。建议定期备份。

**Q: 可以自定义主题吗？**
A: 支持 light/dark/system 三种主题，可在 settings.toml 中修改。

**Q: 周期任务会无限生成吗？**
A: 目前不会自动停止，可以手动取消不再需要的任务。

---

## 十二、联系与支持

如遇到问题或有建议，欢迎反馈。
