# 法定自查制度审查工具 v1.0

依据《民航单位法定自查工作规范》(2022) 第七章，对企业制度文件进行 48 项逐条 AI 审查。

---

## 快速开始

### 1. 安装
```bash
bash install.sh
```
按提示输入 DeepSeek API Key。

### 2. 启动
```bash
bash run.sh           # 本地访问 http://localhost:7860
bash run.sh --share   # 生成公网链接分享给他人
```

### 3. 使用
- 浏览器打开显示的地址
- 上传 .docx / .pdf / .txt 制度文件
- 点击「开始审查」
- 查看诊断报告

---

## 文件说明

| 文件 | 说明 |
|------|------|
| `web_app.py` | Web 界面主程序 |
| `analyzer.py` | AI 分析引擎（DeepSeek） |
| `parser.py` | 文档解析器（docx/pdf/txt） |
| `report.py` | Markdown 报告生成 |
| `criteria.yaml` | 48 项审查指标 |
| `install.sh` | 一键安装脚本 |
| `run.sh` | 启动脚本 |

## 环境要求

- Python 3.10+
- DeepSeek API Key（https://platform.deepseek.com 申请）
- 支持 Windows / macOS / Linux

## 数据安全

所有文件在本地处理，不上传至任何第三方服务器。
（使用 --share 模式时，公网隧道服务会中转流量）
