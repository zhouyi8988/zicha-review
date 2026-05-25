#!/usr/bin/env python3
"""
法定自查制度审查工具 — CLI 入口

用法:
    python3 zicha_review.py 制度文件.docx
    python3 zicha_review.py 制度文件.pdf --output 报告.md
    python3 zicha_review.py 制度文件.docx --model deepseek-chat --save-json
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

# 确保能找到同目录的模块
sys.path.insert(0, str(Path(__file__).parent))

from parser import parse_document
from analyzer import analyze_document, load_criteria
from report import generate_report


def main():
    parser = argparse.ArgumentParser(
        description="法定自查制度审查工具 — 对照《民航单位法定自查工作规范》(2022) 诊断企业制度合规性",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python3 zicha_review.py 制度文件.docx
  python3 zicha_review.py 制度文件.pdf -o 审查报告.md
  python3 zicha_review.py 制度文件.docx --model deepseek-chat --save-json
        """,
    )
    parser.add_argument("file", help="要审查的制度文件（支持 .docx / .pdf / .txt）")
    parser.add_argument(
        "-o", "--output", help="输出报告路径（默认自动生成）"
    )
    parser.add_argument(
        "--model",
        default="deepseek-chat",
        help="DeepSeek 模型名称（默认: deepseek-chat）",
    )
    parser.add_argument(
        "--save-json",
        action="store_true",
        help="同时保存 AI 原始分析结果 JSON",
    )
    parser.add_argument(
        "--criteria",
        default=None,
        help="自定义审查指标 YAML 文件路径",
    )
    args = parser.parse_args()

    print(f"{'='*60}")
    print(f"  法定自查制度审查工具 v1.0")
    print(f"  依据《民航单位法定自查工作规范》(2022)")
    print(f"{'='*60}")
    print(f"")

    # Step 1: 解析文档
    print(f"📖 正在解析文件: {args.file}")
    try:
        doc_text = parse_document(args.file)
        print(f"   解析完成: {len(doc_text)} 字符")
    except Exception as e:
        print(f"❌ 解析失败: {e}")
        sys.exit(1)

    # Step 2: AI 分析
    print(f"")
    try:
        result = analyze_document(
            doc_text,
            criteria_path=args.criteria,
            model=args.model,
        )
    except Exception as e:
        print(f"❌ AI 分析失败: {e}")
        sys.exit(1)

    # Step 3: 保存 JSON（可选）
    if args.save_json:
        json_path = Path(args.file).stem + "_analysis.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"💾 分析结果 JSON 已保存: {json_path}")

    # Step 4: 生成报告
    print(f"")
    output_path = args.output
    criteria = load_criteria(args.criteria)
    report = generate_report(result, args.file, output_path, criteria)

    # Step 5: 终端摘要
    total = result["total_count"]
    passed = result["total_passed"]
    score = round(passed / total * 100, 1)

    print(f"")
    print(f"{'='*60}")
    print(f"  审查完成")
    print(f"  合规率: {score}% ({passed}/{total})")
    if passed < total:
        print(f"  不合规项: {total - passed} 项")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
