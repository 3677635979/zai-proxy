# ZAI Proxy API 用户指南 / User Guide

## 📖 目录 / Table of Contents

1. [快速开始](#快速开始)
2. [安装说明](#安装说明)
3. [配置说明](#配置说明)
4. [使用方式](#使用方式)
5. [Web界面使用](#web界面使用)
6. [GUI启动器使用](#gui启动器使用)
7. [API调用示例](#api调用示例)
8. [构建可执行文件](#构建可执行文件)
9. [故障排除](#故障排除)

---

## 快速开始 / Quick Start

### 最简单的方式（推荐）

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动GUI启动器
python launcher.py
```

在GUI中配置Host和Port，点击"▶️ Start Server"即可！

---

## 安装说明 / Installation

### 前置要求
- Python 3.10 或更高版本
- pip (Python包管理器)

### 步骤

1. **克隆或下载项目**
```bash
git clone <repository-url>
cd zai-proxy-api
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **配置环境（可选）**
```bash
cp .env.example .env
# 编辑 .env 文件根据需要修改配置
```

---

## 配置说明 / Configuration

### 配置方式（按优先级）

1. **环境变量** （最高优先级）
```bash
export HOST=0.0.0.0
export PORT=8001
export DEBUG=False
```

2. **.env 文件**
```env
HOST=0.0.0.0
PORT=8001
DEBUG=False
WORKERS=1
LOG_LEVEL=INFO
PROXY_URL=https://chat.z.ai
REQUEST_TIMEOUT=300
```

3. **config.json 文件**
```json
{
  "server": {
    "host": "0.0.0.0",
    "port": 8001,
    "debug": false,
    "workers": 1,
    "log_level": "INFO"
  },
  "api": {
    "proxy_url": "https://chat.z.ai",
    "request_timeout": 300
  }
}
```

### 配置参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| HOST | 服务监听地址 | 0.0.0.0 |
| PORT | 服务监听端口 | 8001 |
| DEBUG | 调试模式 | False |
| WORKERS | 工作进程数 | 1 |
| LOG_LEVEL | 日志级别 | INFO |
| PROXY_URL | 上游API地址 | https://chat.z.ai |
| REQUEST_TIMEOUT | 请求超时时间(秒) | 300 |

---

## 使用方式 / Usage Methods

### 方式1: 命令行启动

```bash
python main.py
```

服务启动后：
- Web UI: http://localhost:8001
- API文档: http://localhost:8001/docs
- Health检查: http://localhost:8001/health

### 方式2: GUI启动器（推荐）

```bash
python launcher.py
```

**特点:**
- ✅ 可视化配置界面
- ✅ 一键启动/停止
- ✅ 实时日志显示
- ✅ 快速打开Web UI

### 方式3: Docker

```bash
# 构建镜像
docker build -t zai-proxy-api .

# 运行容器
docker run -d \
  --name zai-proxy-api \
  -p 8001:8001 \
  -e DEBUG=False \
  zai-proxy-api
```

### 方式4: 可执行文件

```bash
# 构建
python build.py

# 运行（Windows）
dist\blackboxai2api-launcher.exe

# 运行（Linux/Mac）
./dist/blackboxai2api-launcher
```

---

## Web界面使用 / Web Interface Guide

### 访问Web UI

启动服务后，在浏览器中访问: `http://localhost:8001`

### 界面说明

**配置面板（左侧）:**
- **API Key**: 输入你的Bearer Token
- **Model**: 选择要使用的模型
- **Enable Streaming**: 切换流式/非流式响应

**聊天面板（右侧）:**
- **消息区域**: 显示对话历史
- **输入框**: 输入你的问题
- **Send Message**: 发送消息

### 使用步骤

1. 输入你的API Key（会自动保存在浏览器）
2. 选择一个模型（如 GLM-4.6）
3. 在输入框输入问题
4. 点击"Send Message"或按Enter键
5. 查看实时响应

### 特色功能

- 🎨 **美观界面**: 现代化深色主题
- ⚡ **实时流式**: 支持流式响应，看到AI思考过程
- 💭 **思维链**: 显示模型的推理过程
- 📝 **代码高亮**: 自动识别和高亮代码块
- 💾 **自动保存**: API Key保存在本地存储
- 📱 **响应式**: 支持手机和平板访问

---

## GUI启动器使用 / GUI Launcher Guide

### 启动

```bash
python launcher.py
```

### 界面元素

**配置区域:**
- **Host**: 服务监听地址（默认 0.0.0.0）
- **Port**: 服务监听端口（默认 8001）
- **Debug Mode**: 是否开启调试模式

**控制按钮:**
- **▶️ Start Server**: 启动服务
- **⏹️ Stop Server**: 停止服务
- **🌐 Open Web UI**: 在浏览器中打开Web界面

**状态显示:**
- 🟢 Running: 服务运行中
- ⚪ Stopped: 服务已停止

**日志区域:**
- 显示服务器实时日志
- 启动成功后显示访问地址

### 使用流程

1. 打开GUI启动器
2. 根据需要修改Host和Port
3. 点击"▶️ Start Server"
4. 等待服务启动（约2-3秒）
5. 点击"🌐 Open Web UI"打开浏览器

---

## API调用示例 / API Examples

### 使用 curl

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "model": "glm-4.6",
    "messages": [
      {"role": "user", "content": "你好，请介绍一下你自己"}
    ],
    "stream": false
  }'
```

### 使用 Python (requests)

```python
import requests

url = "http://localhost:8001/v1/chat/completions"
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer YOUR_API_KEY"
}
data = {
    "model": "glm-4.6",
    "messages": [
        {"role": "user", "content": "你好，请介绍一下你自己"}
    ],
    "stream": False
}

response = requests.post(url, headers=headers, json=data)
print(response.json())
```

### 使用 Python (OpenAI库)

```python
import openai

openai.api_base = "http://localhost:8001/v1"
openai.api_key = "YOUR_API_KEY"

response = openai.ChatCompletion.create(
    model="glm-4.6",
    messages=[
        {"role": "user", "content": "你好，请介绍一下你自己"}
    ],
    stream=True
)

for chunk in response:
    if 'choices' in chunk:
        delta = chunk['choices'][0].get('delta', {})
        if 'content' in delta:
            print(delta['content'], end='', flush=True)
```

### 使用 JavaScript (fetch)

```javascript
const response = await fetch('http://localhost:8001/v1/chat/completions', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': 'Bearer YOUR_API_KEY'
  },
  body: JSON.stringify({
    model: 'glm-4.6',
    messages: [
      { role: 'user', content: '你好，请介绍一下你自己' }
    ],
    stream: false
  })
});

const data = await response.json();
console.log(data);
```

---

## 构建可执行文件 / Build Executable

### 使用 build.py

```bash
python build.py
```

这会在 `dist/` 目录生成两个文件：
- `blackboxai2api`: API服务可执行文件
- `blackboxai2api-launcher`: GUI启动器可执行文件

### Windows 上构建

```bash
python build.py
```

生成：
- `dist/blackboxai2api.exe`
- `dist/blackboxai2api-launcher.exe`

### Linux/Mac 上构建

```bash
python build.py
```

生成：
- `dist/blackboxai2api`
- `dist/blackboxai2api-launcher`

赋予执行权限：
```bash
chmod +x dist/blackboxai2api
chmod +x dist/blackboxai2api-launcher
```

### 分发

将 `dist/` 目录下的文件打包分发即可，无需安装Python环境。

---

## 故障排除 / Troubleshooting

### 问题1: 端口已被占用

**错误**: `Address already in use`

**解决**:
```bash
# 查找占用端口的进程
lsof -i :8001  # Mac/Linux
netstat -ano | findstr :8001  # Windows

# 更改端口
# 方式1: 在GUI中修改Port
# 方式2: 修改 .env 中的 PORT=8002
```

### 问题2: 模块导入失败

**错误**: `ModuleNotFoundError: No module named 'fastapi'`

**解决**:
```bash
# 确保已安装依赖
pip install -r requirements.txt

# 如果使用虚拟环境，确保已激活
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate  # Windows
```

### 问题3: API Key无效

**错误**: `401 Unauthorized`

**解决**:
- 确保在Authorization头中正确传递了Bearer Token
- 检查Token是否有效
- 查看服务器日志确认Token格式

### 问题4: 请求超时

**错误**: `Request timeout`

**解决**:
```env
# 增加超时时间（.env文件）
REQUEST_TIMEOUT=600
```

### 问题5: GUI启动器无法启动

**错误**: `tk module not found`

**解决**:
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# macOS (通常已包含)
# Windows (通常已包含)
```

### 问题6: Web UI 样式未加载

**解决**:
- 确保 `api/static` 和 `api/templates` 目录存在
- 检查文件权限
- 清除浏览器缓存

---

## 支持的模型 / Supported Models

| Model ID | 模型名称 | 说明 |
|----------|---------|------|
| glm-4.6 | GLM-4.6 | 标准对话模型 |
| glm-4.5V | GLM-4.5V | 多模态模型（支持图片） |
| glm-4.5 | GLM-4.5 | 标准对话模型 |
| glm-4.6-search | GLM-4.6-SEARCH | 搜索增强模型 |
| glm-4.6-advanced-search | GLM-4.6-ADVANCED-SEARCH | 高级搜索模型 |
| glm-4.6-nothinking | GLM-4.6-NOTHINKING | 无思维链模型 |

---

## API端点 / API Endpoints

| 端点 | 方法 | 说明 |
|------|------|------|
| `/` | GET | Web UI界面 |
| `/v1/chat/completions` | POST | 聊天完成接口 |
| `/v1/models` | GET | 获取支持的模型列表 |
| `/health` | GET | 健康检查 |
| `/docs` | GET | API文档（Debug模式） |

---

## 最佳实践 / Best Practices

1. **生产环境**:
   - 设置 `DEBUG=False`
   - 使用反向代理（Nginx/Caddy）
   - 启用HTTPS
   - 限制CORS来源

2. **性能优化**:
   - 根据负载调整 `WORKERS` 数量
   - 合理设置 `REQUEST_TIMEOUT`
   - 使用CDN加速静态资源

3. **安全建议**:
   - 不要在客户端暴露API Key
   - 定期轮换Token
   - 监控异常请求
   - 启用访问日志

4. **监控**:
   - 检查 `/health` 端点
   - 监控服务器日志
   - 设置告警通知

---

## 更新日志 / Changelog

### v1.0.0 (Latest)
- ✅ 添加美观的Web UI
- ✅ 添加GUI启动器
- ✅ 修复Authorization头处理bug
- ✅ 修复非流式响应bug
- ✅ 简化配置系统
- ✅ 改进错误处理
- ✅ 更新文档

---

## 获取帮助 / Get Help

- 📖 查看 [README.md](README.md)
- 📋 查看 [IMPROVEMENTS.md](IMPROVEMENTS.md)
- 🐛 提交问题: GitHub Issues
- 📧 联系支持: (your-email)

---

**祝使用愉快！ / Enjoy!** 🎉
