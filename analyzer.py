"""AI 分析器：调用 DeepSeek API 对制度文档进行逐条诊断"""

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import requests
import yaml


def load_criteria(criteria_path: str | None = None) -> list[dict[str, Any]]:
    """加载审查指标"""
    if criteria_path is None:
        # PyInstaller 打包后的路径
        if getattr(sys, 'frozen', False):
            base = Path(sys._MEIPASS)
        else:
            base = Path(__file__).parent
        criteria_path = base / "criteria.yaml"
    with open(criteria_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data["criteria"]


def get_api_key() -> str:
    """获取 DeepSeek API key"""
    # 优先使用环境变量
    key = os.environ.get("DEEPSEEK_API_KEY", "")
    if key:
        return key
    # 再尝试 .env 文件（EXE 同目录）
    env_path = Path(sys.executable).parent / ".env" if getattr(sys, 'frozen', False) else Path.home() / ".hermes" / ".env"
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line.startswith("DEEPSEEK_API_KEY=") and not line.startswith("#"):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError(
        "未找到 DEEPSEEK_API_KEY！\n"
        "请在 EXE 同目录创建 .env 文件，内容: DEEPSEEK_API_KEY=你的key\n"
        "或设置环境变量: set DEEPSEEK_API_KEY=你的key"
    )


def build_prompt(criteria: list[dict], doc_text: str) -> str:
    """构建发送给 DeepSeek 的系统提示和用户消息"""
    # 构建指标列表（包含 id + category + description）
    criteria_list = "\n".join(
        f"{i+1}. [{c['id']}] [{c['category']}] {c['description']}"
        for i, c in enumerate(criteria)
    )

    system_prompt = f"""你是一名民航法定自查制度审查专家。你的任务是审查企业提交的法定自查制度文件，
判断该文件是否覆盖了《民航单位法定自查工作规范》(2022) 第七章要求的所有内容。

审查规则：
1. 逐条判断 48 项指标，每条输出 compliant（合规/已覆盖）、compliant_detail（制度中的具体条文或说明）、
   non_compliant_detail（缺失或不完善的具体说明）
2. "合规"标准：制度文件中能找到对应条款，且条款内容实质覆盖了指标要求。
   - 如果制度中提到了某个概念但未展开具体内容，属于**不合规**。
   - 如果制度中的描述与规范要求有实质性差距，属于**不合规**。
3. 如果制度没有明确提到某一条要求，输出 compliant=false，并在 non_compliant_detail 中说明缺失了什么。
4. **内容逐项对比规则（重要）**：对于描述中包含"至少包含N项"、"覆盖N项"、或列举了具体子项清单的指标，
   必须将制度中的实际内容与指标要求的子项清单逐一对比，逐条列出制度已覆盖和未覆盖的子项。
   仅凭"制度提到了类似概念"不能判定为合规——必须确认每一项子要求都已被覆盖。
   示例：指标要求"至少包含A、B、C、D四项"，制度只写了A、B、C，则必须判定为不合规，并在
   non_compliant_detail 中明确指出"缺少D"。
5. 直接判断，不要犹豫。依据制度文本做判断，不要推测"应该会有"。
6. 输出必须是严格合法的 JSON 格式，不要包含任何 JSON 之外的内容。
7. category 字段必须严格使用指标列表中给出的分类名称，不得自行修改或翻译。

输出格式：
{{
  "overall_summary": "整体评估摘要（2-3句话，概括制度覆盖情况和主要问题）",
  "results": [
    {{
      "id": "ZC-01",
      "category": "总则",
      "compliant": true,
      "compliant_detail": "制度第X条规定了……",
      "non_compliant_detail": ""
    }},
    ...
  ],
  "category_scores": {{
    "总则": {{"total": 3, "passed": 2}},
    ...
  }}
}}

审查指标列表（共 {len(criteria)} 项）：
{criteria_list}
"""
    user_prompt = f"""请审查以下企业的法定自查制度文件。

=== 制度文件内容开始 ===
{doc_text}
=== 制度文件内容结束 ===

请按照系统提示中的 JSON 格式，逐条输出 48 项指标的审查结果。
注意：只输出 JSON，不要输出任何其他内容。"""

    return system_prompt, user_prompt


def call_deepseek(
    system_prompt: str, user_prompt: str, api_key: str, model: str = "deepseek-chat"
) -> str:
    """调用 DeepSeek API"""
    response = requests.post(
        "https://api.deepseek.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.1,
            "max_tokens": 16384,
        },
        timeout=300,
    )
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


def parse_response(raw: str) -> dict[str, Any]:
    """解析 DeepSeek 返回的 JSON，处理常见的 JSON 外包裹文本"""
    # Try to extract JSON from markdown code blocks
    json_match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", raw, re.DOTALL)
    if json_match:
        raw = json_match.group(1).strip()

    # Try direct parse
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    # Try to find { ... } block
    brace_match = re.search(r"\{.*\}", raw, re.DOTALL)
    if brace_match:
        try:
            return json.loads(brace_match.group(0))
        except json.JSONDecodeError:
            pass

    raise ValueError(f"无法解析 DeepSeek 返回的 JSON。原始返回:\n{raw[:1000]}")


def analyze_document(
    doc_text: str,
    criteria_path: str | None = None,
    model: str = "deepseek-chat",
    api_key: str | None = None,
) -> dict[str, Any]:
    """
    对制度文档进行完整分析。

    返回:
        {
            "overall_summary": str,
            "results": [{id, category, compliant, compliant_detail, non_compliant_detail}, ...],
            "category_scores": {category: {total, passed}},
            "total_passed": int,
            "total_count": int,
        }
    """
    criteria = load_criteria(criteria_path)
    if api_key is None:
        api_key = get_api_key()

    print(f"📄 文档长度: {len(doc_text)} 字符")
    print(f"📋 审查指标: {len(criteria)} 项")
    print(f"🤖 正在调用 DeepSeek API ({model}) 进行审查...")

    system_prompt, user_prompt = build_prompt(criteria, doc_text)

    raw_response = call_deepseek(system_prompt, user_prompt, api_key, model)
    result = parse_response(raw_response)

    # Validate results
    results = result.get("results", [])
    if len(results) != len(criteria):
        print(f"⚠️  API 返回了 {len(results)} 项结果，预期 {len(criteria)} 项")

    # Calculate totals
    total_passed = sum(1 for r in results if r.get("compliant"))
    result["total_passed"] = total_passed
    result["total_count"] = len(criteria)

    # Ensure category_scores
    if "category_scores" not in result:
        cat_scores = {}
        for r in results:
            cat = r.get("category", "其他")
            if cat not in cat_scores:
                cat_scores[cat] = {"total": 0, "passed": 0}
            cat_scores[cat]["total"] += 1
            if r.get("compliant"):
                cat_scores[cat]["passed"] += 1
        result["category_scores"] = cat_scores

    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python analyzer.py <文件路径> [--model deepseek-chat]")
        sys.exit(1)

    from parser import parse_document

    filepath = sys.argv[1]
    model = "deepseek-chat"
    for i, arg in enumerate(sys.argv):
        if arg == "--model" and i + 1 < len(sys.argv):
            model = sys.argv[i + 1]

    doc_text = parse_document(filepath)
    result = analyze_document(doc_text, model=model)

    # 简要输出
    print(f"\n{'='*60}")
    print(f"审查完成: {result['total_passed']}/{result['total_count']} 项合规")
    print(f"\n{result['overall_summary']}")

    print("\n按类别统计:")
    for cat, scores in result.get("category_scores", {}).items():
        bar = "█" * scores["passed"] + "░" * (scores["total"] - scores["passed"])
        print(f"  {cat}: {scores['passed']}/{scores['total']} {bar}")

    # 列出不合规项
    failed = [r for r in result["results"] if not r.get("compliant")]
    if failed:
        print(f"\n❌ 不合规项 ({len(failed)} 项):")
        for r in failed:
            print(f"  [{r['id']}] {r['category']}")
            print(f"    问题: {r.get('non_compliant_detail', 'N/A')[:200]}")
