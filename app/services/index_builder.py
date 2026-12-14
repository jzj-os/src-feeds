"""检索索引子进程构建器:python -m app.services.index_builder [index_dir]。

为什么出进程:jieba 分词是纯 Python CPU 工作,进程内(哪怕后台线程)重建
会长时间占住 GIL,饿死 uvicorn 事件循环——整个服务(HTTP/MCP/健康检查)
在重建期间无响应。语料到 5 万+ 文档(生产 v2 实测)后重建是分钟级,
必须放到独立进程执行,主进程构建期间用旧索引继续应答。

与 build_index 的关系:本模块只是薄壳,复用 build_index(读库→分词→
BM25→落盘);主进程通过 subprocess 生命周期收割结果(见 search_index
.maybe_rebuild),成功后从磁盘加载新索引。
"""

import sys

from app.db import SessionLocal
from app.services import search_index


def main() -> int:
    index_dir = sys.argv[1] if len(sys.argv) > 1 else search_index.DEFAULT_INDEX_DIR
    db = SessionLocal()
    try:
        index = search_index.build_index(db, index_dir)
        print(f"[index-builder] 完成: {index.size} docs -> {index_dir}")
        return 0
    except Exception as e:  # noqa: BLE001 — 退出码交给主进程判定
        print(f"[index-builder] 失败: {type(e).__name__}: {e}")
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
