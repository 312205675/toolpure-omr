# ToolPure OMR Service

光学乐谱识别（OMR）微服务，基于 [oemer](https://github.com/moon blindness/oemer)（MIT 许可）实现端到端深度学习 OMR，将乐谱图片转换为 MusicXML。

## 技术栈

- **oemer** - 端到端 OMR 引擎（基于 PyTorch 深度学习）
- **FastAPI** - Web 框架
- **uvicorn** - ASGI 服务器
- **music21** - 乐理处理库

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/omr` | 上传乐谱图片（FormData: `image`），返回 MusicXML |
| GET | `/health` | 健康检查 |
| GET | `/` | 服务信息 |

### 支持的图片格式

PNG, JPG, JPEG, WebP（最大 10MB）

## 本地开发

```bash
# 安装依赖
pip install -r requirements.txt

# 启动开发服务器（热重载）
uvicorn main:app --reload

# 服务默认运行在 http://localhost:8000
```

## Docker 部署

```bash
# 构建镜像
docker build -t toolpure-omr .

# 运行容器
docker run -p 8000:8000 toolpure-omr

# 服务运行在 http://localhost:8000
```

## Cloudflare Pages 集成

在 Cloudflare Pages 项目设置中配置环境变量：

```
OMR_URL=https://your-omr-service-url.example.com
```

Cloudflare Pages Function (`/api/pm/omr`) 会将图片请求转发到此服务 URL。

## 许可证

oemer 使用 MIT 许可证。
