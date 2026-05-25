# 法定自查制度审查工具 — Docker 镜像

FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gradio

# 复制源码
COPY criteria.yaml .
COPY parser.py .
COPY analyzer.py .
COPY report.py .
COPY web_app.py .

# 暴露端口
EXPOSE 7860

# 启动
CMD ["python3", "web_app.py"]
