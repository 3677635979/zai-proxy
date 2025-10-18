# 构建说明 / Build Instructions

## 🎯 构建目标 / Build Targets

本项目支持构建为独立可执行文件，无需Python环境即可运行。

---

## 📋 准备工作 / Prerequisites

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

这将安装所有必要的依赖，包括PyInstaller。

### 2. 测试运行

在构建前，确保应用能正常运行：

```bash
# 测试主程序
python main.py

# 测试GUI启动器
python launcher.py
```

---

## 🔨 构建步骤 / Build Steps

### 方法1: 使用构建脚本（推荐）

```bash
python build.py
```

此脚本会：
1. 检测当前操作系统
2. 自动包含所有静态资源和模板
3. 构建两个可执行文件：
   - `blackboxai2api`: API服务
   - `blackboxai2api-launcher`: GUI启动器

### 方法2: 手动构建

#### 构建API服务

```bash
pyinstaller main.py \
  --onefile \
  --name=blackboxai2api \
  --add-data="api/templates:api/templates" \
  --add-data="api/static:api/static" \
  --noconfirm
```

#### 构建GUI启动器

```bash
pyinstaller launcher.py \
  --onefile \
  --name=blackboxai2api-launcher \
  --add-data="api/templates:api/templates" \
  --add-data="api/static:api/static" \
  --noconfirm
```

**注意**: Windows上使用 `;` 而不是 `:` 分隔路径：
```bash
--add-data="api/templates;api/templates"
```

---

## 📦 构建产物 / Build Artifacts

构建完成后，在 `dist/` 目录下会生成：

### Windows
```
dist/
├── blackboxai2api.exe
└── blackboxai2api-launcher.exe
```

### Linux/macOS
```
dist/
├── blackboxai2api
└── blackboxai2api-launcher
```

---

## 🚀 运行可执行文件 / Running Executables

### Windows

#### 方式1: GUI启动器（推荐）
双击 `blackboxai2api-launcher.exe`

#### 方式2: 命令行
```cmd
blackboxai2api.exe
```

### Linux/macOS

#### 赋予执行权限
```bash
chmod +x dist/blackboxai2api
chmod +x dist/blackboxai2api-launcher
```

#### 运行
```bash
# GUI启动器
./dist/blackboxai2api-launcher

# 或直接运行API服务
./dist/blackboxai2api
```

---

## 📝 配置文件 / Configuration Files

可执行文件会在运行目录查找配置：

1. **环境变量** (最高优先级)
2. `.env` 文件
3. `config.json` 文件
4. 默认值

建议在可执行文件同目录创建 `.env` 或 `config.json`。

### 创建 .env 文件

```bash
# 在 dist/ 目录
cd dist

# 创建配置文件
cat > .env << EOF
HOST=0.0.0.0
PORT=8001
DEBUG=False
PROXY_URL=https://chat.z.ai
REQUEST_TIMEOUT=300
EOF
```

---

## 🎁 分发打包 / Distribution Package

### 推荐的分发结构

```
zai-proxy-api/
├── blackboxai2api-launcher.exe  (或 blackboxai2api-launcher)
├── blackboxai2api.exe           (或 blackboxai2api)
├── .env.example
├── config.json.example
├── README.md
└── USER_GUIDE.md
```

### 创建分发包

#### Windows (ZIP)
```bash
cd dist
mkdir zai-proxy-api
copy blackboxai2api.exe zai-proxy-api/
copy blackboxai2api-launcher.exe zai-proxy-api/
copy ../.env.example zai-proxy-api/
copy ../config.json.example zai-proxy-api/
copy ../README.md zai-proxy-api/
copy ../USER_GUIDE.md zai-proxy-api/

# 打包为ZIP
powershell Compress-Archive -Path zai-proxy-api -DestinationPath zai-proxy-api-windows.zip
```

#### Linux/macOS (tar.gz)
```bash
cd dist
mkdir zai-proxy-api
cp blackboxai2api zai-proxy-api/
cp blackboxai2api-launcher zai-proxy-api/
cp ../.env.example zai-proxy-api/
cp ../config.json.example zai-proxy-api/
cp ../README.md zai-proxy-api/
cp ../USER_GUIDE.md zai-proxy-api/
chmod +x zai-proxy-api/blackboxai2api*

# 打包为tar.gz
tar czf zai-proxy-api-linux.tar.gz zai-proxy-api/
```

---

## 🔍 故障排除 / Troubleshooting

### 问题1: 构建失败 - 缺少模块

**错误**: `ModuleNotFoundError during build`

**解决**:
```bash
# 确保所有依赖已安装
pip install -r requirements.txt --upgrade
```

### 问题2: 静态文件未包含

**错误**: 运行时提示找不到模板或静态文件

**解决**:
确保使用了正确的 `--add-data` 参数：
```bash
--add-data="api/templates:api/templates"
--add-data="api/static:api/static"
```

### 问题3: 可执行文件过大

**解决**:
使用 `--exclude-module` 排除不需要的模块：
```bash
pyinstaller main.py \
  --onefile \
  --exclude-module tkinter \
  --exclude-module matplotlib \
  --exclude-module numpy
```

### 问题4: Windows Defender 误报

**解决**:
1. 签名可执行文件（需要代码签名证书）
2. 提交到 Windows Defender 白名单
3. 用户手动添加到排除列表

### 问题5: 启动速度慢

**原因**: PyInstaller打包的程序首次启动需要解压

**优化**:
- 使用 `--onefile` 生成单文件（推荐）
- 或使用 `--onedir` 生成目录版（启动更快）

---

## 📊 构建选项对比 / Build Options Comparison

| 选项 | 优点 | 缺点 |
|------|------|------|
| --onefile | 单个文件，易分发 | 启动稍慢，体积较大 |
| --onedir | 启动快，体积小 | 多个文件，分发复杂 |
| --windowed | 无控制台窗口 | 难以调试 |
| --console | 可见日志输出 | 有控制台窗口 |

**推荐配置**: `--onefile --console` （易分发且便于调试）

---

## 🔐 高级构建选项 / Advanced Build Options

### 添加图标（Windows）

```bash
pyinstaller main.py \
  --onefile \
  --icon=icon.ico \
  --name=blackboxai2api
```

### 隐藏控制台窗口

```bash
pyinstaller launcher.py \
  --onefile \
  --noconsole \
  --name=blackboxai2api-launcher
```

### 优化体积

```bash
pyinstaller main.py \
  --onefile \
  --strip \
  --optimize=2
```

### UPX压缩（需要安装UPX）

```bash
pyinstaller main.py \
  --onefile \
  --upx-dir=/path/to/upx
```

---

## 📱 跨平台构建 / Cross-Platform Builds

**注意**: PyInstaller不支持交叉编译，必须在目标平台上构建。

### 构建策略

1. **Windows**: 在Windows机器上构建
2. **Linux**: 在Linux机器上构建（或WSL/Docker）
3. **macOS**: 在macOS机器上构建

### 使用Docker构建Linux版本

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY . /app

RUN pip install -r requirements.txt
RUN python build.py

# 提取构建产物
CMD ["cp", "-r", "dist/", "/output/"]
```

```bash
docker build -t zai-proxy-builder .
docker run -v $(pwd)/output:/output zai-proxy-builder
```

---

## ✅ 构建检查清单 / Build Checklist

构建前检查：
- [ ] 所有依赖已安装
- [ ] 代码在开发环境可正常运行
- [ ] 静态文件和模板完整
- [ ] 配置示例文件准备好

构建后测试：
- [ ] 可执行文件可以启动
- [ ] Web UI可以访问
- [ ] API端点正常工作
- [ ] 配置文件加载正常
- [ ] 日志输出正常

分发前确认：
- [ ] 包含README和用户指南
- [ ] 包含配置示例
- [ ] 文件权限正确
- [ ] 压缩包大小合理

---

## 📚 参考资源 / References

- [PyInstaller文档](https://pyinstaller.readthedocs.io/)
- [Python打包指南](https://packaging.python.org/)
- 项目README.md
- 项目USER_GUIDE.md

---

**构建完成后记得测试！ / Always test after building!** 🎉
