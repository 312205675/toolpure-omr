"""
ToolPure OMR Service - 光学乐谱识别微服务
基于 oemer（MIT 许可）的端到端 OMR，将乐谱图片转换为 MusicXML。

端点：
  POST /omr     - 上传乐谱图片，返回 MusicXML
  GET  /health  - 健康检查
  GET  /        - 服务信息
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import tempfile
import logging
import traceback

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="ToolPure OMR Service", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 允许的图片类型
ALLOWED_CONTENT_TYPES = ["image/png", "image/jpeg", "image/jpg", "image/webp"]
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@app.post("/omr")
async def recognize_score(image: UploadFile = File(...)):
    """接收乐谱图片，返回识别出的 MusicXML。

    处理流程：
      1. 校验文件类型和大小
      2. 保存到临时文件
      3. 调用 oemer 进行端到端 OMR：
         - 五线谱提取（Staff line extraction）
         - 音符检测（Note detection）
         - 节奏估计（Rhythm estimation）
         - MusicXML 导出
      4. 返回 MusicXML 字符串
    """

    # 校验文件类型
    if image.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type: {image.content_type}. Allowed: {ALLOWED_CONTENT_TYPES}",
        )

    # 读取文件内容并校验大小
    contents = await image.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // 1024 // 1024} MB",
        )

    # 保存到临时文件
    suffix = os.path.splitext(image.filename or "upload.png")[1] or ".png"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(contents)
        tmp_path = tmp.name

    logger.info(f"Processing OMR for file: {image.filename}, saved to: {tmp_path}")

    try:
        # 使用 oemer 进行端到端 OMR
        # 步骤 1：五线谱提取
        # 步骤 2：音符检测
        # 步骤 3：节奏估计
        # 步骤 4：MusicXML 导出
        from oemer import MODULE_PATH
        from oemer.erate import estimate

        result = estimate(tmp_path)

        # estimate 返回值可能是字符串、字典或对象，统一提取 MusicXML
        if isinstance(result, str):
            musicxml = result
        elif isinstance(result, dict) and "musicxml" in result:
            musicxml = result["musicxml"]
        elif hasattr(result, "musicxml"):
            musicxml = result.musicxml
        else:
            musicxml = str(result)

        logger.info(f"OMR completed successfully, MusicXML length: {len(musicxml)}")

        return {"status": "success", "musicxml": musicxml}

    except ImportError as e:
        logger.error(f"oemer not installed properly: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"OMR dependency not available: {str(e)}",
        )
    except Exception as e:
        logger.error(f"OMR failed: {e}\n{traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail=f"OMR failed: {str(e)}",
        )
    finally:
        # 清理临时文件
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


@app.get("/health")
async def health():
    """健康检查端点。"""
    return {"status": "ok", "service": "toolpure-omr"}


@app.get("/")
async def root():
    """服务信息端点。"""
    return {
        "service": "ToolPure OMR Service",
        "version": "1.0.0",
        "endpoints": {
            "POST /omr": "Upload sheet music image, returns MusicXML",
            "GET /health": "Health check",
        },
    }
