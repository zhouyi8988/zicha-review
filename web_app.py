#!/usr/bin/env python3
"""法定自查制度审查工具 — Web 版（Apple 极简风）"""

import sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import gradio as gr

from parser import parse_document
from analyzer import analyze_document, load_criteria
from report import generate_report

criteria = load_criteria()

# ── Apple 风格 CSS ────────────────────────────────────────────
CUSTOM_CSS = """
* { font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', sans-serif; }
.gradio-container { max-width: 880px !important; margin: 0 auto !important; }
body { background: #f5f5f7; }

/* Header */
.header {
    text-align: center; padding: 3rem 1rem 1.5rem;
}
.header h1 {
    font-size: 2rem; font-weight: 700; color: #1d1d1f;
    letter-spacing: -0.5px; margin: 0 0 0.4rem;
}
.header p {
    font-size: 0.95rem; color: #86868b; margin: 0;
    font-weight: 400;
}

/* Upload card */
.upload-card {
    background: #ffffff;
    border-radius: 20px;
    padding: 2.5rem 2rem;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    text-align: center;
    margin: 1rem 0;
}
.upload-card .icon { font-size: 2.5rem; margin-bottom: 0.8rem; }
.upload-card .title {
    font-size: 1.1rem; font-weight: 600; color: #1d1d1f;
    margin-bottom: 0.4rem;
}
.upload-card .hint {
    font-size: 0.85rem; color: #86868b;
}

/* Uploaded badge */
.uploaded-badge {
    display: inline-flex; align-items: center; gap: 0.4rem;
    background: #f0fdf4; color: #16a34a;
    padding: 0.35rem 0.9rem; border-radius: 20px;
    font-size: 0.82rem; font-weight: 500;
    margin: 0.5rem 0;
}
.uploaded-badge .dot {
    width: 7px; height: 7px; background: #22c55e;
    border-radius: 50%;
}

/* Button */
.primary-btn {
    background: #0071e3 !important; border: none !important;
    color: white !important; font-weight: 600 !important;
    font-size: 0.95rem !important; padding: 0.7rem 2.5rem !important;
    border-radius: 12px !important; cursor: pointer !important;
    transition: all 0.15s !important; letter-spacing: -0.2px !important;
}
.primary-btn:hover { background: #0077ed !important; transform: scale(1.02) !important; }

/* Results */
.result-container {
    background: #ffffff;
    border-radius: 20px;
    padding: 2rem;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    margin: 1rem 0;
}
.score-circle {
    width: 120px; height: 120px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    margin: 0 auto 1rem;
}
.score-inner {
    width: 98px; height: 98px; border-radius: 50%;
    background: #f5f5f7;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
}
.score-num {
    font-size: 2rem; font-weight: 700; line-height: 1;
    letter-spacing: -1px;
}
.score-label {
    font-size: 0.7rem; color: #86868b; font-weight: 500;
    margin-top: 2px;
}

.category-row {
    display: flex; flex-wrap: wrap; gap: 0.5rem;
    margin: 1rem 0;
}
.cat-tag {
    display: inline-flex; align-items: center; gap: 0.35rem;
    padding: 0.35rem 0.75rem; border-radius: 10px;
    font-size: 0.78rem; font-weight: 500;
}
.cat-tag .ct-dot { width: 6px; height: 6px; border-radius: 50%; }
.cat-tag.good { background: #f0fdf4; color: #16a34a; }
.cat-tag.good .ct-dot { background: #22c55e; }
.cat-tag.warn { background: #fffbeb; color: #d97706; }
.cat-tag.warn .ct-dot { background: #f59e0b; }
.cat-tag.bad  { background: #fef2f2; color: #dc2626; }
.cat-tag.bad .ct-dot  { background: #ef4444; }

/* Detail item */
.detail-box {
    border-bottom: 1px solid #f0f0f0;
    padding: 0.7rem 0;
    font-size: 0.88rem; line-height: 1.5;
}
.detail-box:last-child { border-bottom: none; }
.detail-box .d-id {
    font-weight: 600; color: #1d1d1f;
    font-size: 0.78rem; margin-right: 0.3rem;
}
.detail-box .d-desc { color: #1d1d1f; }
.detail-box .d-note {
    margin-top: 0.25rem; padding: 0.4rem 0.6rem;
    border-radius: 8px; font-size: 0.8rem;
}
.detail-box.ok .d-note { background: #f0fdf4; color: #16a34a; }
.detail-box.ng .d-note { background: #fef2f2; color: #dc2626; }

/* Progress */
.progress-box {
    text-align: center; padding: 2rem;
    color: #86868b; font-size: 0.9rem;
}
.progress-box .pbar {
    width: 200px; height: 4px; background: #e5e5ea;
    border-radius: 2px; margin: 0.8rem auto;
    overflow: hidden;
}
.progress-box .pfill {
    height: 100%; background: #0071e3;
    border-radius: 2px;
    transition: width 0.3s ease;
}
.spinner {
    width: 28px; height: 28px;
    border: 2.5px solid #e5e5ea;
    border-top-color: #0071e3;
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    margin: 0 auto 0.8rem;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* Empty state */
.empty-state {
    text-align: center; padding: 3rem 1rem;
    color: #c7c7cc;
}
.empty-state .es-icon { font-size: 2.5rem; margin-bottom: 0.5rem; }
.empty-state .es-text { font-size: 0.9rem; }
"""

# ── 颜色工具 ─────────────────────────────────────────────────
def ring_style(score: float) -> str:
    c = "#34c759" if score >= 90 else ("#ff9f0a" if score >= 70 else "#ff3b30")
    return f"background: conic-gradient({c} {score}%, #e5e5ea {score}%);"
def score_color(score: float) -> str:
    return "#34c759" if score >= 90 else ("#ff9f0a" if score >= 70 else "#ff3b30")
def cat_class(pct: float) -> str:
    if pct == 100: return "good"
    elif pct >= 60: return "warn"
    return "bad"

# ── 审查函数 ─────────────────────────────────────────────────
def review_file(file, api_key_input, progress=gr.Progress()):
    if file is None:
        return _empty_html(), _empty_html(), ""

    if not api_key_input or not api_key_input.strip():
        return """
        <div class="result-container" style="text-align:center">
            <div style="font-size:2rem;margin-bottom:0.5rem">🔑</div>
            <div style="font-size:0.95rem;color:#ff3b30;font-weight:500">请先填写 API Key</div>
            <div style="font-size:0.8rem;color:#86868b;margin-top:0.3rem">在上方输入框中粘贴 DeepSeek API Key</div>
        </div>
        """, "", ""

    api_key = api_key_input.strip()

    filename = Path(file.name).name

    try:
        progress(0.1, desc="Parsing document...")
        time.sleep(0.1)
        doc_text = parse_document(file.name)
        progress(0.3, desc=f"Document parsed ({len(doc_text)} chars)")

        progress(0.35, desc="AI analyzing...")
        result = analyze_document(doc_text, model="deepseek-chat", api_key=api_key)
        progress(0.85, desc="Generating report...")

        report_md = generate_report(result, file.name, criteria=criteria)
        progress(1.0, desc="Done")

        total = result["total_count"]
        passed = result["total_passed"]
        score = round(passed / total * 100, 1)
        failed = total - passed

        # Category tags
        order = ["总则", "组织机构与人员", "能力建设", "自查事项清单", "自查计划", "自查实施", "整改与闭环", "案卷整理", "数据分析与持续改进"]
        cat_tags = ""
        for cat_name in order:
            s = result.get("category_scores", {}).get(cat_name, {"total": 0, "passed": 0})
            pct = round(s["passed"] / s["total"] * 100, 1) if s["total"] else 0
            cls = cat_class(pct)
            cat_tags += f'<span class="cat-tag {cls}"><span class="ct-dot"></span>{cat_name} {s["passed"]}/{s["total"]}</span>'

        # Detail items
        detail_html = ""
        for cat_name in order:
            items = [r for r in result["results"] if r.get("category") == cat_name]
            if not items:
                continue
            detail_html += f'<div style="padding:0.8rem 0 0.3rem;font-weight:600;font-size:0.92rem;color:#1d1d1f;letter-spacing:-0.2px">{cat_name}</div>'
            for item in items:
                ok = item.get("compliant", False)
                cls = "ok" if ok else "ng"
                icon = "✓" if ok else "✗"
                detail_html += f'<div class="detail-box {cls}"><span class="d-id">[{item["id"]}]</span><span class="d-desc">{item.get("description", item["id"])}</span>'
                note = item.get("compliant_detail" if ok else "non_compliant_detail", "")
                if note:
                    detail_html += f'<div class="d-note">{note[:200]}</div>'
                detail_html += '</div>'

        # Result HTML
        result_html = f"""
        <div class="result-container">
            <div class="score-circle" style="{ring_style(score)}">
                <div class="score-inner">
                    <span class="score-num" style="color:{score_color(score)}">{score}%</span>
                    <span class="score-label">合规率</span>
                </div>
            </div>
            <div style="text-align:center;font-size:0.95rem;color:#1d1d1f;font-weight:600;margin-bottom:0.3rem">
                {passed} 项合规 · {failed} 项需整改
            </div>
            <div style="text-align:center;font-size:0.82rem;color:#86868b;margin-bottom:1rem">
                {result.get("overall_summary", "")[:150]}
            </div>
            <div class="category-row">{cat_tags}</div>
            {detail_html}
        </div>
        """

        summary_html = f"""
        <div class="result-container" style="text-align:center">
            <div style="font-size:3rem;font-weight:700;color:{score_color(score)};letter-spacing:-1px">{score}%</div>
            <div style="font-size:0.95rem;color:#1d1d1f;margin:0.3rem 0">{passed}/{total} 项合规</div>
            <div style="font-size:0.82rem;color:#86868b">{
                "制度完善，所有指标已覆盖" if score == 100
                else f"{failed} 项需要整改" if score >= 90
                else f"{failed} 项不合规，建议完善" if score >= 70
                else f"{failed} 项不合规，需大幅整改"
            }</div>
        </div>
        """

        return result_html, summary_html, f"已完成 · {score}%"

    except Exception as e:
        err = f"""
        <div class="result-container" style="text-align:center">
            <div style="font-size:2.5rem;margin-bottom:0.5rem">!</div>
            <div style="font-size:1rem;color:#ff3b30;font-weight:500">审查失败</div>
            <div style="font-size:0.82rem;color:#86868b;margin-top:0.3rem">{str(e)[:200]}</div>
        </div>
        """
        return err, "", ""


def _empty_html():
    return """
    <div class="result-container empty-state">
        <div class="es-icon">📋</div>
        <div class="es-text">上传制度文件后点击审查</div>
    </div>"""

# ── UI ───────────────────────────────────────────────────────
with gr.Blocks(title="法定自查审查", css=CUSTOM_CSS, theme=gr.themes.Base()) as demo:

    # Header
    gr.HTML("""
    <div class="header">
        <h1>法定自查 · 合规审查</h1>
        <p>上传制度文件，AI 自动诊断合规性</p>
    </div>
    """)

    # API Key
    with gr.Row():
        api_key_input = gr.Textbox(
            label="DeepSeek API Key",
            placeholder="粘贴你的 DeepSeek API Key...",
            type="password",
            scale=4,
        )

    # Upload area
    gr.HTML('<div class="upload-card">')
    file_input = gr.File(
        label=None,
        file_types=[".docx", ".pdf", ".txt", ".doc"],
        file_count="single",
        elem_id="file-upload",
    )
    gr.HTML('<div class="hint">支持 DOCX · PDF · TXT</div></div>')

    with gr.Row():
        btn = gr.Button("开始审查", variant="primary", size="lg", elem_classes=["primary-btn"])

    status_text = gr.Textbox(label=None, interactive=False, container=False, visible=False)

    # Results
    result_html = gr.HTML(value=_empty_html())
    summary_html = gr.HTML(visible=False)

    with gr.Accordion("查看完整报告", open=False):
        report_md = gr.Markdown("")

    btn.click(
        fn=review_file,
        inputs=[file_input, api_key_input],
        outputs=[result_html, summary_html, status_text],
    )


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=7860)
    ap.add_argument("--share", action="store_true")
    args = ap.parse_args()

    demo.launch(server_name="0.0.0.0", server_port=args.port, share=args.share)
