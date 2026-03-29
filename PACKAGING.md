# MyTodoList 打包与分发指南

## 方案选择

### 方案一：PyInstaller 打包（推荐）

将 Python 应用打包为独立的 Windows 可执行文件，用户无需安装 Python 和依赖。

#### 优点
- 用户双击即可运行，无需安装任何依赖
- 打包后的文件体积较小（约 10-20MB）
- 跨平台支持（Windows、Mac、Linux）

#### 缺点
- 首次打包需要配置
- 杀毒软件可能误报（需代码签名）

### 方案二：cx_Freeze 打包

另一种打包工具，功能类似 PyInstaller。

### 方案三：Python 安装包

使用 setuptools 打包为 pip 可安装的包。

#### 优点
- 用户通过 `pip install` 安装
- 更新方便

#### 缺点
- 用户需要安装 Python 环境

## 推荐方案：PyInstaller

### 步骤 1：准备图标文件（可选）

在 `assets` 目录下添加 `icon.ico` 作为应用图标。

```bash
# 使用在线工具将 PNG 转为 ICO
# 或使用 Pillow 转换
```

### 步骤 2：安装依赖

```bash
pip install -r requirements.txt
```

### 步骤 3：执行打包

**方式 A：使用批处理脚本（Windows）**

```bash
build.bat
```

**方式 B：手动执行**

```bash
pyinstaller ^
    --name MyTodoList ^
    --icon assets/icon.ico ^
    --windowed ^
    --onefile ^
    --add-data "assets;assets" ^
    --hidden-import PIL._tkinter_finder ^
    src/main.py
```

**参数说明：**
- `--name`：输出文件名
- `--icon`：应用图标
- `--windowed`：不显示控制台窗口
- `--onefile`：打包为单个可执行文件
- `--add-data`：包含资源文件（格式：源路径;目标路径）
- `--hidden-import`：隐藏导入，解决 Tkinter + Pillow 兼容性问题

### 步骤 4：测试打包结果

打包完成后，在 `dist/` 目录下找到 `MyTodoList.exe`，双击运行测试。

## 分发方式

### 方式一：直接分发

将 `dist/MyTodoList.exe` 发送给用户。

### 方式二：创建安装程序

使用 NSIS 或 Inno Setup 创建安装程序。

### 方式三：上传到应用商店

- Microsoft Store（需注册开发者账号）
- 其他第三方软件分发平台

## 注意事项

### 杀毒软件误报

PyInstaller 打包的程序可能被杀毒软件误报为病毒。

**解决方案：**
1. 申请代码签名证书（需付费）
2. 提交到杀毒软件白名单
3. 在分发说明中解释

### 路径问题

打包后的程序，文件路径会变为相对于可执行文件的路径。

### 资源文件

确保资源文件（如背景图片）通过 `--add-data` 参数正确包含。

## 高级配置

### 减小文件体积

使用 UPX 压缩：

```bash
pyinstaller --onefile --upx-dir="C:\upx" src/main.py
```

### 自定义启动画面

```bash
pyinstaller --splash assets/splash.png src/main.py
```

### 打包为文件夹模式（调试方便）

```bash
pyinstaller --onedir src/main.py
```

## 跨平台打包

在 Linux 上打包：

```bash
pyinstaller src/main.py
```

在 Mac 上打包：

```bash
pyinstaller --windowed src/main.py
```
