"""报告生成器：将 AI 分析结果格式化为 Markdown 诊断报告"""

import os
from datetime import datetime
from pathlib import Path
from typing import Any


def generate_report(
    result: dict[str, Any],
    source_file: str,
    output_path: str | None = None,
    criteria: list[dict] | None = None,
) -> str:
    """
    生成 Markdown 格式的审查报告。

    参数:
        result: analyzer.analyze_document() 的返回结果
        source_file: 原始制度文件路径（用于报告标题）
        output_path: 输出路径，默认为 {source_file}_审查报告_{date}.md
        criteria: 审查指标列表（用于补全描述），可选

    返回:
        报告 Markdown 文本
    """
    # Build description lookup from criteria
    desc_map: dict[str, str] = {}
    if criteria:
        for c in criteria:
            desc_map[c["id"]] = c["description"]
    filename = Path(source_file).stem
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    total = result["total_count"]
    passed = result["total_passed"]
    failed = total - passed
    score = round(passed / total * 100, 1) if total > 0 else 0

    # 按类别分组
    categories: dict[str, list[dict]] = {}
    category_names = [
        "总则",
        "组织机构与人员",
        "能力建设",
        "自查事项清单",
        "自查计划",
        "自查实施",
        "整改与闭环",
        "案卷整理",
        "数据分析与持续改进",
    ]
    for cat in category_names:
        categories[cat] = []

    for r in result.get("results", []):
        cat = r.get("category", "其他")
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(r)

    # 构建报告
    lines = []
    lines.append(f"# {filename} — 法定自查制度审查报告")
    lines.append(f"")
    lines.append(f"> 审查时间: {now}")
    lines.append(f"> 审查依据: 《民航单位法定自查工作规范》(2022) 第七章")
    lines.append(f"> 审查指标: {total} 项（全部为规范强制要求）")
    lines.append(f"")

    # === 总体评分 ===
    lines.append(f"## 总体评分")
    lines.append(f"")
    lines.append(f"| 指标 | 数值 |")
    lines.append(f"|------|------|")
    lines.append(f"| 检查项总数 | {total} |")
    lines.append(f"| 合规项 | {passed} |")
    lines.append(f"| 不合规项 | {failed} |")
    lines.append(f"| 合规率 | **{score}%** |")
    lines.append(f"")

    # 合规率评级
    if score >= 90:
        rating = "🟢 良好"
    elif score >= 70:
        rating = "🟡 一般"
    elif score >= 50:
        rating = "🟠 较差"
    else:
        rating = "🔴 严重不足"
    lines.append(f"**综合评级: {rating}**")
    lines.append(f"")

    # 整体摘要
    lines.append(f"### 整体评估")
    lines.append(f"")
    lines.append(f"{result.get('overall_summary', 'N/A')}")
    lines.append(f"")

    # === 按类别统计 ===
    lines.append(f"## 按类别统计")
    lines.append(f"")
    lines.append(f"| 类别 | 总数 | 合规 | 不合规 | 合规率 |")
    lines.append(f"|------|------|------|--------|--------|")

    cat_scores = result.get("category_scores", {})
    for cat_name in category_names:
        scores = cat_scores.get(cat_name, {})
        t = scores.get("total", len(categories.get(cat_name, [])))
        p = scores.get("passed", 0)
        f_failed = t - p
        pct = round(p / t * 100, 1) if t > 0 else 0
        icon = "✅" if pct == 100 else "⚠️" if pct >= 60 else "❌"
        lines.append(f"| {icon} {cat_name} | {t} | {p} | {f_failed} | {pct}% |")
    lines.append(f"")

    # === 逐项诊断 ===
    lines.append(f"## 逐项诊断")
    lines.append(f"")

    for cat_name in category_names:
        items = categories.get(cat_name, [])
        if not items:
            continue

        cat_passed = sum(1 for i in items if i.get("compliant"))
        cat_total = len(items)
        cat_pct = round(cat_passed / cat_total * 100, 1) if cat_total > 0 else 0

        icon = "✅" if cat_pct == 100 else "⚠️" if cat_pct >= 60 else "❌"
        lines.append(f"### {icon} {cat_name}（{cat_passed}/{cat_total}）")
        lines.append(f"")

        for item in items:
            item_id = item["id"]
            desc = desc_map.get(item_id) or item.get("description", item_id)
            compliant = item.get("compliant", False)

            if compliant:
                detail = item.get("compliant_detail", "")
                lines.append(f"**✅ [{item_id}] {desc}**")
                if detail:
                    lines.append(f"")
                    lines.append(f"> {detail}")
            else:
                detail = item.get("non_compliant_detail", "")
                lines.append(f"**❌ [{item_id}] {desc}**")
                if detail:
                    lines.append(f"")
                    lines.append(f"> ⚠️ {detail}")

            lines.append(f"")

    # === 改进建议 ===
    lines.append(f"## 改进优先级")
    lines.append(f"")

    if failed == 0:
        lines.append(f"🎉 所有 {total} 项检查指标均已合规，无需整改。")
    else:
        lines.append(f"以下按类别列出不合规项，建议按优先级逐一整改：")
        lines.append(f"")

        for cat_name in category_names:
            items = categories.get(cat_name, [])
            cat_failed = [i for i in items if not i.get("compliant")]
            if not cat_failed:
                continue

            lines.append(f"### {cat_name}（{len(cat_failed)} 项待整改）")
            lines.append(f"")
            for i, item in enumerate(cat_failed, 1):
                desc = desc_map.get(item["id"]) or item.get("description", item["id"])
                detail = item.get("non_compliant_detail", "")
                lines.append(f"{i}. **[{item['id']}] {desc}**")
                if detail:
                    lines.append(f"   - {detail}")
            lines.append(f"")

    report = "\n".join(lines)

    # 保存
    if output_path is None:
        date_str = datetime.now().strftime("%Y%m%d_%H%M")
        output_path = f"{source_file}_审查报告_{date_str}.md"

    # 确保输出到当前目录或指定路径
    output = Path(output_path)
    output.write_text(report, encoding="utf-8")
    print(f"📝 报告已保存: {output}")

    return report


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 2:
        print("用法: python report.py <result.json> [source_file]")
        sys.exit(1)

    with open(sys.argv[1], encoding="utf-8") as f:
        result = json.load(f)

    source = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
    report = generate_report(result, source)
    print(report)
