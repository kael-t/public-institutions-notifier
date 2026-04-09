FROM python:3.9-slim

LABEL maintainer="notifier"
LABEL description="政府网站公告爬取与通知服务"

# 设置工作目录
WORKDIR /app

# 设置环境变量（避免 Python 缓冲输出）
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 安装 Python 依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目代码
COPY . .

# 创建数据目录
RUN mkdir -p /app/data/logs

# 暴露端口（如未来需要健康检查）
# EXPOSE 8080

# 默认命令：单次执行模式
CMD ["python", "main.py", "--mode", "once"]
