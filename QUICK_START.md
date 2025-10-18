# ⚡ 快速开始 / Quick Start

## 🎯 5分钟上手指南

### Step 1: 安装依赖 (30秒)

```bash
pip install -r requirements.txt
```

### Step 2: 启动服务 (10秒)

**方式A: 使用GUI启动器（最简单）**

```bash
python launcher.py
```

点击 "▶️ Start Server"，完成！

**方式B: 命令行启动**

```bash
python main.py
```

### Step 3: 使用服务

打开浏览器访问: **http://localhost:8001**

就这么简单！🎉

---

## 🖥️ GUI启动器预览

```
┌─────────────────────────────────────────┐
│   🚀 ZAI Proxy API Launcher             │
├─────────────────────────────────────────┤
│   ⚙️ Configuration                      │
│   Host: 0.0.0.0                         │
│   Port: 8001                            │
│   ☐ Debug Mode                          │
├─────────────────────────────────────────┤
│  ▶️ Start   ⏹️ Stop   🌐 Open Web UI    │
├─────────────────────────────────────────┤
│   Status: 🟢 Running                    │
├─────────────────────────────────────────┤
│   📋 Server Logs                        │
│   ✅ Server started successfully!       │
│   📍 http://localhost:8001              │
└─────────────────────────────────────────┘
```

---

## 🌐 Web界面预览

访问 http://localhost:8001 后，你会看到：

```
┌──────────────────────────────────────────────────────┐
│              🚀 ZAI Proxy API                        │
│         OpenAI-Compatible Chat Interface             │
├───────────────────┬──────────────────────────────────┤
│  ⚙️ Configuration │  Chat Panel                      │
│                   │                                  │
│  API Key: ****    │  👤 You: Hello!                  │
│  Model: GLM-4.6   │  🤖 Assistant: Hi! How can I     │
│  ☑ Streaming      │     help you today?              │
│                   │                                  │
│  [Clear Chat]     │  ┌─────────────────────────┐    │
│                   │  │ Type your message...     │    │
│                   │  └─────────────────────────┘    │
│                   │  [Send Message]                  │
└───────────────────┴──────────────────────────────────┘
```

---

## 📝 基本使用流程

### 1. 在Web界面使用

1. 输入API Key
2. 选择模型（如 GLM-4.6）
3. 输入你的问题
4. 点击Send或按Enter
5. 查看AI回复

### 2. 通过API调用

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "model": "glm-4.6",
    "messages": [{"role": "user", "content": "Hello"}],
    "stream": true
  }'
```

---

## 🎨 主要特性

✅ **零配置**: 开箱即用，默认配置已优化  
✅ **美观界面**: 现代化深色主题UI  
✅ **易于使用**: GUI启动器，无需命令行  
✅ **实时响应**: 支持流式输出  
✅ **多模型**: 支持6种GLM模型  
✅ **兼容性**: 完全兼容OpenAI API格式  

---

## 🚀 进阶使用

### 构建可执行文件

```bash
python build.py
```

生成的文件在 `dist/` 目录：
- `blackboxai2api-launcher.exe` (Windows)
- `blackboxai2api-launcher` (Linux/Mac)

### 使用Docker

```bash
docker build -t zai-proxy-api .
docker run -d -p 8001:8001 zai-proxy-api
```

### 自定义配置

创建 `.env` 文件：

```env
HOST=0.0.0.0
PORT=8080
DEBUG=True
```

---

## 📚 详细文档

- 📖 [README.md](README.md) - 完整说明
- 👤 [USER_GUIDE.md](USER_GUIDE.md) - 用户指南
- 🔨 [BUILD_INSTRUCTIONS.md](BUILD_INSTRUCTIONS.md) - 构建说明
- ✨ [IMPROVEMENTS.md](IMPROVEMENTS.md) - 改进说明

---

## 🆘 遇到问题？

### 端口被占用

```bash
# 方法1: 在GUI中改Port为8002
# 方法2: 修改 .env
PORT=8002
```

### 模块未找到

```bash
pip install -r requirements.txt
```

### API Key无效

确保在请求头中正确传递Bearer Token：

```
Authorization: Bearer YOUR_API_KEY
```

---

## 🎯 最佳实践

1. **首次使用**: 用GUI启动器，熟悉后再用命令行
2. **测试API**: 用Web UI测试，确认可用后再编程调用
3. **生产部署**: 用Docker或构建为exe
4. **安全建议**: 不要暴露API Key，使用HTTPS

---

## 📊 支持的模型

| 模型 | 说明 |
|------|------|
| glm-4.6 | 通用对话 |
| glm-4.6-search | 搜索增强 |
| glm-4.6-advanced-search | 高级搜索 |
| glm-4.5V | 多模态 |
| glm-4.5 | 通用对话 |
| glm-4.6-nothinking | 无思维链 |

---

## 🎉 现在就开始！

```bash
# 1. 克隆项目
git clone <repo-url>
cd zai-proxy-api

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动
python launcher.py
```

**就这么简单！** 🚀

---

## 💡 小技巧

- **快捷键**: 在Web UI输入框按Enter发送，Shift+Enter换行
- **流式模式**: 启用后可以看到AI实时生成内容
- **思维链**: 某些模型会显示推理过程（💭标记）
- **代码高亮**: 在消息中的代码块会自动高亮
- **保存配置**: API Key会自动保存在浏览器

---

**开始你的AI之旅！ / Start Your AI Journey!** ✨
