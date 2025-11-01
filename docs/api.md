# 123云盘 Chat API 文档

本文档描述了 123云盘兼容 OpenAI Chat Completions 格式的 API。服务通过 FastAPI 对外提供统一的 `/v1` 前缀接口，并将请求代理到智谱 ZAI 模型。

## 基础信息

- **基础 URL**：`http://<HOST>:<PORT>/v1`
  - 默认情况下服务监听 `0.0.0.0:8001`，因此本地可通过 `http://localhost:8001/v1` 访问。
- **协议**：HTTPS/HTTP（部署时请优先使用 HTTPS）。
- **认证方式**：所有业务接口都要求在请求头中携带 `Authorization: Bearer <access_token>`。
  - 该 Token 为上游 ZAI 平台颁发的访问凭证，本服务不会为调用方生成或缓存 Token。

## 通用请求头

| Header            | 说明                                                                 |
|-------------------|----------------------------------------------------------------------|
| `Authorization`   | 必填。`Bearer <access_token>`，即 ZAI 平台的访问令牌。                |
| `Content-Type`    | 建议设置为 `application/json`。                                      |
| `Accept`          | 默认为 `*/*`，可按需指定。                                           |

如果缺少 `Authorization` 头，将返回 `401 Unauthorized`。

## 快速开始

```bash
curl -X POST "http://localhost:8001/v1/chat/completions" \
  -H "Authorization: Bearer <your_zai_token>" \
  -H "Content-Type: application/json" \
  -d '{
        "model": "glm-4.6",
        "messages": [
          {"role": "system", "content": "你是一名乐于助人的助手"},
          {"role": "user", "content": "帮我总结一下黑箱逆向 API 的特点"}
        ],
        "stream": false
      }'
```

---

## 接口列表

### 1. 获取可用模型

- **URL**：`GET /models`
- **认证**：需要
- **说明**：返回当前服务允许使用的模型列表。

**示例响应**：

```json
{
  "object": "list",
  "data": [
    {"id": "glm-4.6", "name": "GLM-4.6"},
    {"id": "glm-4.5V", "name": "GLM-4.5V"},
    {"id": "glm-4.5", "name": "GLM-4.5"},
    {"id": "glm-4.6-search", "name": "GLM-4.6-SEARCH"},
    {"id": "glm-4.6-advanced-search", "name": "GLM-4.6-ADVANCED-SEARCH"},
    {"id": "glm-4.6-nothinking", "name": "GLM-4.6-NOTHINKING"}
  ],
  "success": true
}
```

### 2. 生成聊天补全

- **URL**：`POST /chat/completions`
- **认证**：需要
- **说明**：兼容 OpenAI Chat Completions 的入参，支持流式与非流式返回。

#### 2.1 请求体参数

| 字段           | 类型                | 必填 | 默认值 | 说明 |
|----------------|---------------------|------|--------|------|
| `model`        | `string`            | 是   | -      | 要使用的模型 ID，必须在 `/models` 返回列表内。 |
| `messages`     | `Message[]`         | 是   | -      | 聊天上下文，详见下文消息格式。 |
| `stream`       | `boolean`           | 否   | `false`| 是否开启流式返回。 |
| `temperature`  | `number`            | 否   | `0.7`  | 取值范围 0~2，数值越大回复越发散。 |
| `top_p`        | `number`            | 否   | `0.9`  | Top-p 采样阈值。 |
| `max_tokens`   | `integer`           | 否   | `8192` | 生成回复的最大 token 数限制。 |

#### 2.2 消息格式

每条消息包含以下字段：

| 字段     | 类型        | 说明 |
|----------|-------------|------|
| `role`   | `string`     | 消息角色，可为 `system` / `user` / `assistant` 等。 |
| `content`| `string` 或 `array` | 文本内容，或多模态输入。 |

- **纯文本消息**：`content` 为字符串。
- **图文混合消息**：`content` 为包含两个元素的数组，符合 OpenAI 多模态格式，示例如下：

```json
{
  "role": "user",
  "content": [
    {"type": "text", "text": "请描述图片中的内容"},
    {
      "type": "input_image",
      "image_url": {
        "url": "data:image/png;base64,<BASE64_ENCODED_IMAGE>"
      }
    }
  ]
}
```

服务会自动将其转换为目标平台所需的结构，并在需要时下发 `data.imageBase64` 等字段。

#### 2.3 非流式响应示例

当 `stream=false` 时，接口一次性返回完整结果：

```json
{
  "id": "chatcmpl-5a0f8c15-e0a5-4b59-8d41-4cb445e4c9e6",
  "object": "chat.completion",
  "created": 1727688181,
  "model": "glm-4.6",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "黑箱逆向 API 主要特点包括兼容 OpenAI 接口、支持流式输出及多模型代理…"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": null
}
```

#### 2.4 流式响应示例

当 `stream=true` 时，返回 `text/event-stream`，采用 Server-Sent Events (SSE) 格式输出。常见事件如下：

```
data: {"id":"chatcmpl-e035...","object":"chat.completion.chunk","created":1727688182,"model":"glm-4.6","choices":[{"index":0,"delta":{"role":"assistant","content":"以下是"},"finish_reason":null}],"usage":null}

data: {"id":"chatcmpl-e035...","object":"chat.completion.chunk","created":1727688182,"model":"glm-4.6","choices":[{"index":0,"delta":{"content":"总结"},"finish_reason":null}],"usage":null}

data: {"id":"chatcmpl-e035...","object":"chat.completion.chunk","created":1727688183,"model":"glm-4.6","choices":[{"index":0,"delta":{"content":"……"},"finish_reason":null}],"usage":null}

data: {"id":"chatcmpl-e035...","object":"chat.completion.chunk","created":1727688184,"model":"glm-4.6","choices":[{"index":0,"delta":{"content":"】"},"finish_reason":"stop"}],"usage":{"prompt_tokens":345,"completion_tokens":256,"total_tokens":601}}

data: [DONE]
```

- 某些模型会增加 `"phase": "thinking"` 的片段，对应 `delta.reasoning_content` 字段。
- 客户端应持续读取事件流，直到收到 `data: [DONE]` 后再断开连接。

#### 2.5 错误返回

| 状态码 | 说明 | 返回体示例 |
|--------|------|------------|
| `400`  | 模型不在允许列表 | `{ "detail": "Model xxx is not allowed. Allowed models are: ..." }` |
| `401`  | 缺少或无效的 `Authorization` 头 | `{ "message": "Unauthorized: Access token is missing" }` |
| `500`  | 服务内部错误 | `{ "message": "An internal server error occurred." }` |

### 3. 健康检查

- **URL**：`GET /health`
- **认证**：无需
- **说明**：用于部署自检或监控，返回固定状态。

**响应示例**：

```json
{"status": "ok"}
```

---

## 配置说明

服务通过环境变量进行配置，常用项如下：

| 环境变量 | 默认值 | 说明 |
|----------|--------|------|
| `HOST`   | `0.0.0.0` | 监听地址。 |
| `PORT`   | `8001`    | 服务端口。 |
| `DEBUG`  | `False`   | 开启后可访问内置 `/docs` Swagger 页面，并输出更详细日志。 |
| `WORKERS`| `1`       | Uvicorn 工作进程数量。 |
| `LOG_LEVEL` | `INFO` | 日志级别。 |
| `PROXY_URL` | `https://chat.z.ai` | 上游 ZAI 平台地址。 |

在生产环境中还应通过反向代理或防火墙限制可信来源，并妥善管理上游访问令牌。

---

如对接过程中遇到问题，请先确认 Token 有效、模型在允许列表内，以及请求体与本文件描述一致。随后可查看服务日志以协助定位问题。
