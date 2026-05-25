#!/usr/bin/env python3
"""法定自查制度审查工具 — Web 版（精美 UI）"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import gradio as gr

from parser import parse_document
from analyzer import analyze_document, load_criteria
from report import generate_report

criteria = load_criteria()

# ── 自定义 CSS ──────────────────────────────────────────────
CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }

.gradio-container { max-width: 1100px !important; margin: 0 auto !important; }

/* Header */
.app-header {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    text-align: center;
}
.app-header h1 {
    color: #e94560;
    font-size: 2rem;
    font-weight: 800;
    margin: 0 0 0.5rem 0;
    letter-spacing: -0.5px;
}
.app-header p {
    color: #a0aec0;
    font-size: 0.95rem;
    margin: 0;
    line-height: 1.6;
}
.app-header .badge-row {
    display: flex;
    justify-content: center;
    gap: 0.75rem;
    margin-top: 1rem;
    flex-wrap: wrap;
}
.app-header .badge {
    background: rgba(233, 69, 96, 0.15);
    border: 1px solid rgba(233, 69, 96, 0.3);
    color: #e94560;
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 500;
}

/* Upload */
.upload-box {
    background: #1e293b;
    border: 2px dashed #334155;
    border-radius: 12px;
    padding: 1rem;
    transition: border-color 0.2s;
}
.upload-box:hover { border-color: #e94560; }

/* Score */
.score-container {
    display: flex;
    align-items: center;
    gap: 1.5rem;
    background: #1e293b;
    border-radius: 16px;
    padding: 1.5rem 2rem;
    margin: 1rem 0;
}
.score-ring {
    width: 100px; height: 100px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
}
.score-ring-inner {
    width: 82px; height: 82px;
    border-radius: 50%;
    background: #0f172a;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
}
.score-ring-inner .num {
    font-size: 1.8rem; font-weight: 800;
    line-height: 1;
}
.score-ring-inner .label {
    font-size: 0.65rem; color: #94a3b8;
    margin-top: 2px;
}
.score-text h3 {
    margin: 0 0 0.3rem 0;
    font-size: 1.2rem; font-weight: 700;
    color: #f1f5f9;
}
.score-text p {
    margin: 0; font-size: 0.9rem; color: #94a3b8;
    line-height: 1.5;
}

/* Category grid */
.cat-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.75rem;
    margin: 1rem 0;
}
@media (max-width: 768px) { .cat-grid { grid-template-columns: repeat(2, 1fr); } }
.cat-card {
    background: #1e293b;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    border-left: 4px solid #334155;
}
.cat-card.pass  { border-left-color: #22c55e; }
.cat-card.warn  { border-left-color: #f59e0b; }
.cat-card.fail  { border-left-color: #ef4444; }
.cat-card .name {
    font-size: 0.85rem; font-weight: 600;
    color: #cbd5e1; margin-bottom: 0.4rem;
}
.cat-card .bar-outer {
    height: 6px; background: #334155;
    border-radius: 3px; overflow: hidden;
    margin: 0.5rem 0;
}
.cat-card .bar-inner {
    height: 100%; border-radius: 3px;
    transition: width 0.8s ease;
}
.cat-card .stats {
    display: flex; justify-content: space-between;
    font-size: 0.75rem; color: #94a3b8;
}
.cat-card .stats span { font-weight: 600; }

/* Detail sections */
.detail-block {
    background: #1e293b;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin: 0.75rem 0;
}
.detail-block h4 {
    margin: 0 0 0.8rem 0;
    font-size: 1rem; font-weight: 600;
}
.detail-item {
    padding: 0.6rem 0.8rem;
    border-radius: 8px;
    margin: 0.3rem 0;
    font-size: 0.88rem;
    line-height: 1.5;
}
.detail-item.pass { background: rgba(34,197,94,0.08); color: #86efac; }
.detail-item.fail { background: rgba(239,68,68,0.08); color: #fca5a5; }
.detail-item .tag {
    display: inline-block;
    padding: 0.1rem 0.5rem;
    border-radius: 4px;
    font-size: 0.7rem;
    font-weight: 600;
    margin-right: 0.4rem;
}
.detail-item.pass .tag { background: rgba(34,197,94,0.2); color: #4ade80; }
.detail-item.fail .tag { background: rgba(239,68,68,0.2); color: #f87171; }
.detail-item .detail-text {
    margin-top: 0.3rem;
    font-size: 0.8rem;
    color: #94a3b8;
    padding-left: 0.4rem;
    border-left: 2px solid #334155;
}

/* Progress */
.progress-container {
    background: #1e293b;
    border-radius: 16px;
    padding: 2rem;
    text-align: center;
    margin: 1rem 0;
}
.progress-step {
    display: flex; align-items: center;
    gap: 0.75rem; padding: 0.6rem 0;
    color: #64748b; font-size: 0.9rem;
}
.progress-step.active { color: #e94560; font-weight: 600; }
.progress-step.done { color: #22c55e; }
.progress-step .dot {
    width: 10px; height: 10px;
    border-radius: 50%; flex-shrink: 0;
}
.progress-step .dot.wait { background: #334155; }
.progress-step .dot.active { background: #e94560; animation: pulse 1s infinite; }
.progress-step .dot.done { background: #22c55e; }
@keyframes pulse {
    0%, 100% { opacity: 1; } 50% { opacity: 0.4; }
}

/* Spinner */
.spinner {
    width: 32px; height: 32px;
    border: 3px solid #334155;
    border-top-color: #e94560;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
    margin: 0 auto 1rem;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* Buttons */
.primary-btn {
    background: linear-gradient(135deg, #e94560, #c23152) !important;
    border: none !important;
    color: white !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    padding: 0.75rem 2rem !important;
    border-radius: 10px !important;
    cursor: pointer !important;
    transition: all 0.2s !important;
}
.primary-btn:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 16px rgba(233,69,96,0.4) !important;
}
"""

# ── 评分环形颜色 ────────────────────────────────────────────
def ring_style(score: float) -> str:
    if score >= 90:
        c = "#22c55e"
    elif score >= 70:
        c = "#f59e0b"
    else:
        c = "#ef4444"
    return f"background: conic-gradient({c} {score}%, #334155 {score}%);"

def score_color(score: float) -> str:
    if score >= 90: return "#22c55e"
    elif score >= 70: return "#f59e0b"
    else: return "#ef4444"

# ── 主审查函数 ──────────────────────────────────────────────
def review_file(file, progress=gr.Progress()):
    if file is None:
        return _empty_state(), "", "", "", ""

    filepath = file.name
    filename = Path(filepath).name

    try:
        # Step 1: 解析文档
        progress(0.1, desc="📖 正在解析文档...")
        time.sleep(0.2)
        doc_text = parse_document(filepath)
        progress(0.3, desc=f"✅ 文档解析完成（{len(doc_text)} 字符）")

        # Step 2: AI 分析
        progress(0.35, desc="🤖 正在调用 AI 模型逐条审查...")
        result = analyze_document(doc_text, model="deepseek-chat")
        progress(0.85, desc="📝 正在生成诊断报告...")

        # Step 3: 生成报告
        report_md = generate_report(result, filepath, criteria=criteria)
        progress(1.0, desc="✅ 审查完成")

        # ── 构建结果 HTML ──
        total = result["total_count"]
        passed = result["total_passed"]
        score = round(passed / total * 100, 1)

        # 类别卡片
        cat_scores = result.get("category_scores", {})
        cat_cards_html = ""
        order = [
            "总则", "组织机构与人员", "能力建设",
            "自查事项清单", "自查计划", "自查实施",
            "整改与闭环", "案卷整理", "数据分析与持续改进",
        ]
        for cat_name in order:
            s = cat_scores.get(cat_name, {"total": 0, "passed": 0})
            t = s.get("total", 0)
            p = s.get("passed", 0)
            pct = round(p / t * 100, 1) if t > 0 else 0
            if pct == 100:
                cls = "pass"
            elif pct >= 60:
                cls = "warn"
            else:
                cls = "fail"
            bar_color = "#22c55e" if pct == 100 else ("#f59e0b" if pct >= 60 else "#ef4444")
            cat_cards_html += f"""
            <div class="cat-card {cls}">
                <div class="name">{cat_name}</div>
                <div class="stats"><span style="color:{bar_color}">{p}/{t} 合规</span><span>{pct}%</span></div>
                <div class="bar-outer"><div class="bar-inner" style="width:{pct}%;background:{bar_color}"></div></div>
            </div>"""

        # 逐项详情
        detail_html = ""
        for cat_name in order:
            items = [r for r in result.get("results", []) if r.get("category") == cat_name]
            if not items:
                continue
            passed_cat = sum(1 for i in items if i.get("compliant"))
            total_cat = len(items)
            pct_cat = round(passed_cat / total_cat * 100, 1) if total_cat > 0 else 0

            cat_items = ""
            for item in items:
                item_id = item["id"]
                desc = item.get("description", item_id)
                compliant = item.get("compliant", False)
                if compliant:
                    detail = item.get("compliant_detail", "")
                    cat_items += f"""
                    <div class="detail-item pass">
                        <span class="tag">✓ 合规</span> <strong>[{item_id}]</strong> {desc}
                        {f'<div class="detail-text">{detail}</div>' if detail else ''}
                    </div>"""
                else:
                    detail = item.get("non_compliant_detail", "")
                    cat_items += f"""
                    <div class="detail-item fail">
                        <span class="tag">✗ 不合规</span> <strong>[{item_id}]</strong> {desc}
                        {f'<div class="detail-text">{detail}</div>' if detail else ''}
                    </div>"""

            cat_icon = "✅" if pct_cat == 100 else "⚠️" if pct_cat >= 60 else "❌"
            detail_html += f"""
            <div class="detail-block">
                <h4 style="color:{score_color(pct_cat)}">{cat_icon} {cat_name}（{passed_cat}/{total_cat} · {pct_cat}%）</h4>
                {cat_items}
            </div>"""

        # ── 结果 HTML ──
        result_html = f"""
        <div style="padding:0.5rem 0">

        <!-- 评分环 -->
        <div class="score-container">
            <div class="score-ring" style="{ring_style(score)}">
                <div class="score-ring-inner">
                    <span class="num" style="color:{score_color(score)}">{score}%</span>
                    <span class="label">合规率</span>
                </div>
            </div>
            <div class="score-text">
                <h3 style="color:{score_color(score)}">
                    {"🟢 制度完善" if score >= 90 else "🟡 基本合规" if score >= 70 else "🔴 需大幅整改"}
                </h3>
                <p>48 项检查指标 · {passed} 项合规 · {total - passed} 项不合规</p>
                <p style="margin-top:0.3rem;color:#64748b">{result.get('overall_summary', '')}</p>
            </div>
        </div>

        <!-- 类别卡片 -->
        <div class="cat-grid">{cat_cards_html}</div>

        <!-- 逐项详情 -->
        <h3 style="margin-top:1.5rem;color:#f1f5f9;font-size:1.1rem">📋 逐项诊断</h3>
        {detail_html}

        </div>
        """

        summary_html = f"""
        <div style="text-align:center;padding:1rem">
            <div style="font-size:3rem;font-weight:800;color:{score_color(score)}">{score}%</div>
            <div style="font-size:1.1rem;color:#f1f5f9;font-weight:600">
                {passed}/{total} 项合规
            </div>
            <div style="font-size:0.85rem;color:#94a3b8;margin-top:0.3rem">
                {
                    "🎉 制度完善，所有指标均已覆盖" if score == 100
                    else f"⚠️ {total - passed} 项需要整改" if score >= 90
                    else f"⚠️ {total - passed} 项不合规，建议尽快完善" if score >= 70
                    else f"❌ {total - passed} 项不合规，需大幅整改"
                }
            </div>
        </div>
        """

        return result_html, summary_html, report_md, filename, f"审查完成 · {score}%"

    except Exception as e:
        error_html = f"""
        <div style="text-align:center;padding:3rem">
            <div style="font-size:3rem;margin-bottom:1rem">😞</div>
            <h3 style="color:#ef4444">审查失败</h3>
            <p style="color:#94a3b8">{str(e)}</p>
        </div>
        """
        return error_html, "", "", "", ""


def _empty_state():
    return """
    <div style="text-align:center;padding:4rem 1rem;color:#475569">
        <div style="font-size:3rem;margin-bottom:1rem">📄</div>
        <h3 style="color:#64748b;font-weight:500">上传制度文件开始审查</h3>
        <p style="font-size:0.9rem">支持 .docx / .pdf / .txt 格式</p>
    </div>
    """, "", "", "", ""


# ── UI 构建 ──────────────────────────────────────────────────
with gr.Blocks(
    title="法定自查制度审查工具",
    css=CUSTOM_CSS,
    theme=gr.themes.Base(),
) as demo:

    # Header
    gr.HTML("""
    <div class="app-header">
        <h1>🔍 法定自查制度审查工具</h1>
        <p>依据《民航单位法定自查工作规范》(2022) 第七章<br>对上传的制度文件进行 48 项逐条智能诊断</p>
        <div class="badge-row">
            <span class="badge">📋 48项指标</span>
            <span class="badge">🤖 DeepSeek AI</span>
            <span class="badge">🔒 数据本地处理</span>
            <span class="badge">📄 DOCX/PDF/TXT</span>
        </div>
    </div>
    """)

    # Main layout
    with gr.Row(equal_height=False):
        # ── 左侧：上传 + 摘要 ──
        with gr.Column(scale=4, min_width=320):
            gr.HTML('<div class="upload-box">')
            file_input = gr.File(
                label="📤 上传制度文件",
                file_types=[".docx", ".pdf", ".txt", ".doc"],
                file_count="single",
            )
            gr.HTML('</div>')

            with gr.Row():
                btn = gr.Button("🚀 开始审查", variant="primary", size="lg", elem_classes=["primary-btn"])
                status = gr.Textbox(
                    label="",
                    placeholder="等待上传文件...",
                    interactive=False,
                    container=False,
                )

            # 摘要卡片
            summary_card = gr.HTML(value=_empty_state()[1], elem_id="summary-card")

        # ── 右侧：结果 ──
        with gr.Column(scale=8):
            result_display = gr.HTML(value=_empty_state()[0])
            
            with gr.Accordion("📝 查看 Markdown 诊断报告", open=False):
                report_display = gr.Markdown("", elem_id="report-md")

    # Events
    btn.click(
        fn=review_file,
        inputs=[file_input],
        outputs=[result_display, summary_card, report_display, gr.State(), status],
    )


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=7860)
    ap.add_argument("--share", action="store_true")
    args = ap.parse_args()

    demo.launch(
        server_name="0.0.0.0",
        server_port=args.port,
        share=args.share,
    )
