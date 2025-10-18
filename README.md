# ZAI Proxy API

ZAI 服务代理接口，接口适配 OpenAI Chat API 格式。使用 FastAPI 构建，提供美观的 Web UI 界面和简单的配置，支持独立应用程序、Docker 容器或可执行文件部署。

## ✨ 功能特点

- ✅ 兼容 OpenAI API 格式的聊天完成 API 端点
- 🎨 美观的 Web UI 界面，支持实时聊天测试
- 🚀 简单的 GUI 启动器，无需命令行操作
- 📊 支持流式和非流式响应选项
- 🌐 支持跨源资源共享（CORS）
- 📝 提供日志记录，便于调试和监控
- 🤖 支持多种 GLM 模型（GLM-4.6, GLM-4.5V, GLM-4.5 等）
- 🔍 支持搜索增强模型（GLM-4.6-SEARCH, GLM-4.6-ADVANCED-SEARCH）
- 💡 支持思维链显示（Thinking Process）

## 设置和安装

1. 克隆仓库

2. 安装依赖：

   ```sh
   pip install -r requirements.txt
   ```

3. 配置环境变量：
   - 在根目录创建 `.env` 文件（可复制 `.env.example`）
   - 配置你的服务信息，例如：

     ```env
     HOST=0.0.0.0
     PORT=8001
     DEBUG=False
     PROXY_URL=https://chat.z.ai
     ```

4. 启动 API：

   ```sh
   python main.py
   ```

5. 访问 Web UI：浏览器打开 `http://localhost:8001` 即可使用图形界面测试。

## 🖥️ GUI 启动器

若希望使用可视化界面启动服务，可运行：

```sh
python launcher.py
```

启动器支持：
- 一键启动 / 停止服务
- 自动保存配置到 `.env`
- 快捷打开 Web UI 和文档

## 构建可执行文件

使用 `build.py` 脚本可以构建带有 Web UI 和启动器的独立可执行文件：

```sh
python build.py
```

构建完成后，在 `dist/` 目录下可获得：

- `blackboxai2api`：API 服务可执行文件
- `blackboxai2api-launcher`：可视化启动器可执行文件


## Docker

构建和运行 Docker 容器：

  ```sh
  docker build -t blackboxai2api .
  docker run -d --name blackboxai2api --restart always -p 8001:8001 -e APP_SECRET=你的密钥 blackboxai2api
  ```

## 使用方法

### Web UI 界面

最简单的使用方式是通过浏览器访问 `http://localhost:8001`，在美观的 Web 界面中：

1. 输入你的 API Key（Bearer Token）
2. 选择模型
3. 开始聊天

支持实时流式响应，思维链显示，代码高亮等功能。

### API 调用

向 `/v1/chat/completions` 发送 POST 请求，兼容 OpenAI API 格式。在 Authorization 头中包含你的 `Bearer Token`。

**示例：**

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "model": "glm-4.6",
    "messages": [
      {"role": "user", "content": "你好，介绍一下 FastAPI"}
    ],
    "stream": true
  }'
```

**Python 示例：**

```python
import openai

openai.api_base = "http://localhost:8001/v1"
openai.api_key = "YOUR_API_KEY"

response = openai.ChatCompletion.create(
    model="glm-4.6",
    messages=[
        {"role": "user", "content": "你好，介绍一下 FastAPI"}
    ],
    stream=True
)

for chunk in response:
    print(chunk['choices'][0]['delta'].get('content', ''), end='')
```

## 支持的模型

目前 API 支持以下 GLM 模型：

- `glm-4.6`：GLM-4.6 标准模型
- `glm-4.5V`：GLM-4.5V 多模态模型
- `glm-4.5`：GLM-4.5 标准模型
- `glm-4.6-search`：GLM-4.6 搜索增强模型
- `glm-4.6-advanced-search`：GLM-4.6 高级搜索模型
- `glm-4.6-nothinking`：GLM-4.6 无思维链模型

## 安全性

此 API 使用 Bearer Token 进行身份验证。请确保保管好你的 API Key，不要在客户端代码中暴露它。

## docker 上传

```bash
docker build -t bbapi . 
docker tag bbapi:latest hpyp/bbapi:latest 
docker push hpyp/bbapi:latest  
```

```bash
docker buildx build --platform linux/arm64 -t bbapi-arm64 .
docker tag bbapi-arm64:latest hpyp/bbapi-arm64:latest
docker push hpyp/bbapi-arm64:latest
```
