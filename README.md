# ZAI Proxy API

ZAI 服务逆向接口，接口适配 OpenAI Chat API。使用 FastAPI 构建，提供完整的 OpenAI 兼容接口，支持流式响应、多模态内容和高级搜索功能。

## ✨ 功能特点

- 🔄 **OpenAI 兼容** - 完全兼容 OpenAI Chat Completion API 格式
- 🌊 **流式响应** - 支持流式和非流式两种响应模式
- 🧠 **思维链** - 支持模型思维过程展示（reasoning_content）
- 🔍 **高级搜索** - 集成 Web 搜索和高级搜索能力
- 🖼️ **多模态支持** - 支持文本和图像混合输入
- 🛡️ **安全认证** - 基于 Bearer Token 的身份验证
- 📊 **详细日志** - 完善的日志记录和错误追踪
- 🎨 **交互界面** - 提供友好的 Web UI 界面
- 🐳 **容器化部署** - 支持 Docker 和独立可执行文件部署

## 📦 支持的模型

目前支持以下 GLM 系列模型：

| 模型 ID | 模型名称 | 特性 |
|--------|---------|------|
| `glm-4.6` | GLM-4.6 | 基础模型 |
| `glm-4.5V` | GLM-4.5V | 视觉模型 |
| `glm-4.5` | GLM-4.5 | 基础模型 |
| `glm-4.6-search` | GLM-4.6-SEARCH | 网络搜索 |
| `glm-4.6-advanced-search` | GLM-4.6-ADVANCED-SEARCH | 高级搜索 |
| `glm-4.6-nothinking` | GLM-4.6-NOTHINKING | 无思维链 |

## 🚀 快速开始

### 安装依赖

```bash
# 克隆仓库
git clone <repository-url>
cd zai-proxy-api

# 安装依赖
pip install -r requirements.txt
```

### 配置环境

创建 `.env` 文件并配置以下参数：

```env
# 服务器配置
HOST=0.0.0.0
PORT=8001
DEBUG=False
WORKERS=1
LOG_LEVEL=INFO

# API 配置
PROXY_URL=https://chat.z.ai
REQUEST_TIMEOUT=300

# 认证（必需）
APP_SECRET=your-secret-token-here
```

### 运行服务

```bash
# 直接运行
python main.py

# 或使用 uvicorn
uvicorn api.app:app --host 0.0.0.0 --port 8001
```

## 🐳 Docker 部署

### 构建镜像

```bash
docker build -t zai-proxy-api .
```

### 运行容器

```bash
docker run -d \
  --name zai-proxy-api \
  --restart always \
  -p 8001:8001 \
  -e APP_SECRET=your-secret-token \
  zai-proxy-api
```

### Docker Compose

```yaml
version: '3.8'
services:
  zai-proxy-api:
    build: .
    ports:
      - "8001:8001"
    environment:
      - APP_SECRET=your-secret-token
      - DEBUG=False
      - LOG_LEVEL=INFO
    restart: always
```

## 📖 API 使用

### 基础请求示例

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "model": "glm-4.6",
    "messages": [
      {"role": "user", "content": "你好，介绍一下你自己"}
    ],
    "stream": false
  }'
```

### 流式响应示例

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "model": "glm-4.6",
    "messages": [
      {"role": "user", "content": "写一首关于春天的诗"}
    ],
    "stream": true
  }'
```

### Python 客户端示例

```python
import openai

client = openai.OpenAI(
    api_key="YOUR_TOKEN",
    base_url="http://localhost:8001/v1"
)

response = client.chat.completions.create(
    model="glm-4.6",
    messages=[
        {"role": "user", "content": "你好"}
    ],
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

### 多模态示例（图像 + 文本）

```python
response = client.chat.completions.create(
    model="glm-4.5V",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "这张图片里有什么？"},
                {
                    "type": "image_url",
                    "image_url": {"url": "data:image/jpeg;base64,/9j/4AAQ..."}
                }
            ]
        }
    ]
)
```

## 🔌 API 端点

### 聊天补全

**POST** `/v1/chat/completions`

创建聊天补全请求。

**请求参数：**

```json
{
  "model": "glm-4.6",
  "messages": [
    {"role": "user", "content": "Hello"}
  ],
  "stream": false,
  "temperature": 0.7,
  "top_p": 0.9,
  "max_tokens": 8192,
  "presence_penalty": 0.0,
  "frequency_penalty": 0.0
}
```

**响应示例：**

```json
{
  "id": "chatcmpl-xxx",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "glm-4.6",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "你好！我是 AI 助手..."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 20,
    "total_tokens": 30
  }
}
```

### 模型列表

**GET** `/v1/models`

获取所有可用模型。

### 模型详情

**GET** `/v1/models/{model_id}`

获取特定模型的详细信息和能力。

### 健康检查

**GET** `/v1/health`

检查服务健康状态。

### 交互界面

**GET** `/v1/ui`

访问 Web 用户界面。

## ⚙️ 配置说明

### 环境变量

| 变量 | 说明 | 默认值 |
|-----|------|--------|
| `HOST` | 服务监听地址 | `0.0.0.0` |
| `PORT` | 服务监听端口 | `8001` |
| `DEBUG` | 调试模式 | `False` |
| `WORKERS` | Worker 数量 | `1` |
| `LOG_LEVEL` | 日志级别 | `INFO` |
| `PROXY_URL` | ZAI 代理地址 | `https://chat.z.ai` |
| `REQUEST_TIMEOUT` | 请求超时（秒） | `300` |
| `APP_SECRET` | API 认证密钥 | - |

### 模型特性

不同模型支持的特性：

- **glm-4.6-search**: 启用 Web 搜索
- **glm-4.6-advanced-search**: 启用高级搜索 + MCP 服务器
- **glm-4.6-nothinking**: 禁用思维链展示
- **glm-4.5V**: 支持视觉输入

## 🔧 构建可执行文件

使用 PyInstaller 构建独立可执行文件：

```bash
python build.py
```

生成的可执行文件位于 `dist/` 目录。

## 📝 日志

当 `DEBUG=True` 时，日志会同时输出到：

- 控制台（标准输出）
- `logs/app.log` - 所有日志
- `logs/error.log` - 仅错误日志

## 🔒 安全建议

1. **保护 APP_SECRET**：不要在客户端代码中暴露密钥
2. **使用 HTTPS**：生产环境应使用 HTTPS
3. **限制 CORS**：在生产环境中配置具体的允许源
4. **配置防火墙**：限制服务访问权限
5. **定期更新**：保持依赖包最新

## 🐛 故障排查

### 常见问题

**Q: 401 Unauthorized 错误**
- 检查 Authorization header 是否正确
- 确认 Bearer token 格式：`Bearer YOUR_TOKEN`

**Q: 模型不可用**
- 使用 `/v1/models` 端点查看可用模型
- 确认模型 ID 拼写正确

**Q: 请求超时**
- 增加 `REQUEST_TIMEOUT` 环境变量值
- 检查网络连接

**Q: 流式响应中断**
- 检查客户端是否正确处理 SSE
- 查看服务器日志排查错误

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📮 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 [GitHub Issue](https://github.com/your-repo/issues)
- 邮件：your-email@example.com

---

**注意**：本项目仅供学习和研究使用。请遵守相关服务的使用条款。
