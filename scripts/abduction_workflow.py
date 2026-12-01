"""Antigravity `run_workflow` script for ai-abduction-debates.

Orchestrates the three-persona debate (skeptic, optimist, domain expert),
draft synthesis (debate.md + article_v1.md), and three-reader review
(skimmer, skeptic, enthusiast -> engagement_feedback.md).

Intended to be executed via Antigravity's `run_workflow` tool:
    run_workflow(
        ScriptPath="C:/Projects/ai-abduction-debates/scripts/abduction_workflow.py",
        Description="Run abduction debate and reader feedback workflow",
        Args={
            "topic": "...",
            "hypothesis": "...",
            "axes": "...",
            "sources": ["..."],
            "mode": "full",  # "debate" | "feedback" | "full"
            "article_v1": "...",  # required only when mode == "feedback"
            "worker_model": "inherit"
        }
    )
"""
import json

topic = args.get("topic", "").strip()
hypothesis = args.get("hypothesis", "").strip()
axes = args.get("axes", "妥当性、実現可能性、構造的限界")
sources = args.get("sources", [])
mode = args.get("mode", "full")
worker_model = args.get("worker_model", "inherit")

if not topic or not hypothesis:
    raise ValueError("Both 'topic' and 'hypothesis' must be provided in Args.")

if isinstance(sources, list):
    sources_text = "\n".join(f"- {s}" for s in sources) if sources else "（事前提供の一次資料なし。推測で出典を捏造せず、確認が必要な前提を明記すること）"
else:
    sources_text = str(sources) or "（事前提供の一次資料なし。推測で出典を捏造せず、確認が必要な前提を明記すること）"

DEBATE_PERSONAS = [
    {
        "key": "skeptic",
        "role": "Skeptic Reviewer",
        "instruction": (
            "あなたは冷徹な「懐疑派」です。提示された仮説の論理の飛躍（is-ought問題等）、"
            "定量基準・反証可能性の欠如、チェリーピッキング、アナロジーの破綻点を厳しく指摘してください。"
            "一次資料にない事実や出典を捏造してはいけません。"
        ),
    },
    {
        "key": "optimist",
        "role": "Optimist Reviewer",
        "instruction": (
            "あなたは建設的な「楽観派」です。既存の先行研究・社会実装例との接点を探し、"
            "この仮説が成立する条件・追い風となる潮流・適用可能なスコープを明確に言語化してください。"
            "ただし何でも可能とは言わず、適用対象外の境界も自ら認めてください。出典を捏造してはいけません。"
        ),
    },
    {
        "key": "expert",
        "role": "Domain Expert",
        "instruction": (
            "あなたは対象ドメインの「領域の専門家」です。まず最も適切な専門家像を1つ定義した上で、"
            "実務・学術の既存研究や歴史的事例と照合し、仮説の新規性・構造的限界・見落とされているリスクを評価してください。"
            "一次資料にない論文番号やURLを捏造してはいけません。"
        ),
    },
]

READER_PERSONAS = [
    {
        "key": "reader_a",
        "role": "Reader A (Skimmer)",
        "instruction": (
            "あなたは「読者A（流し読み層）」です。導入の引き、見出しだけで要旨が追えるか、"
            "専門用語の滑らかさ、結論の明快さ、視覚的な読みやすさ（箇条書きや太字の過不足）を評価してください。"
        ),
    },
    {
        "key": "reader_b",
        "role": "Reader B (Skeptical)",
        "instruction": (
            "あなたは「読者B（懐疑的な層）」です。出典のない断定、アナロジーの飛躍、"
            "本文で触れていない構造を結論で唐突に使っていないか、過度な一般化がないかを厳しく指摘し、説得力を判定してください。"
        ),
    },
    {
        "key": "reader_c",
        "role": "Reader C (Enthusiast)",
        "instruction": (
            "あなたは「読者C（熱心な層）」です。記憶に残る比喩や問いかけ、シェアしたくなる核となるエピソード、"
            "さらに深掘りしたくなった点（続編や具体実装への期待）を具体的に挙げてください。"
        ),
    },
]

result = {"mode": mode, "topic": topic, "hypothesis": hypothesis}

if mode in ("debate", "full"):
    phase("1. Three-Perspective Debate")
    log(f"Starting parallel debate for topic: {topic}")

    debate_schema = {
        "type": "object",
        "properties": {
            "persona_label": {"type": "string"},
            "expert_profile": {"type": "string"},
            "points": {"type": "array", "items": {"type": "string"}},
            "core_verdict": {"type": "string"},
        },
        "required": ["persona_label", "points", "core_verdict"],
    }

    debate_results = await parallel(
        DEBATE_PERSONAS,
        lambda p: agent(
            prompt=(
                f"{p['instruction']}\n\n"
                f"テーマ: {topic}\n"
                f"仮説: {hypothesis}\n"
                f"討論の観点: {axes}\n"
                f"利用可能な一次情報:\n{sources_text}\n\n"
                "箇条書き4〜6点（points）と総評（core_verdict）を返してください。"
            ),
            schema=debate_schema,
            role=p["role"],
            type_name="research",
            model=worker_model,
        ),
    )
    result["debate_perspectives"] = debate_results

    phase("2. Synthesize debate.md and article_v1.md")
    log("Synthesizing debate log and first draft article")

    synthesis_schema = {
        "type": "object",
        "properties": {
            "debate_md": {"type": "string"},
            "article_v1_md": {"type": "string"},
        },
        "required": ["debate_md", "article_v1_md"],
    }

    synthesized = await agent(
        prompt=(
            "以下の三者討論の結果を統合し、2つのMarkdown文書を生成してください。\n"
            "1) debate_md: 仮説・討論の観点・三者要約・対立点テーブル・合意点・暫定結論を含む議論ログ。\n"
            "2) article_v1_md: 導入→本論→結論の構成で、読者が引き込まれる論考の初稿（常体・だ・である調）。"
            "事実や出典を捏造せず、一次情報にある根拠だけを使って書いてください。\n\n"
            f"テーマ: {topic}\n"
            f"仮説: {hypothesis}\n"
            f"討論の観点: {axes}\n"
            f"一次情報:\n{sources_text}\n\n"
            f"三者討論データ:\n{json.dumps(debate_results, ensure_ascii=False, indent=2)}"
        ),
        schema=synthesis_schema,
        role="Draft Synthesizer",
        type_name="self",
        model=worker_model,
    )
    result["debate_md"] = synthesized["debate_md"]
    result["article_v1_md"] = synthesized["article_v1_md"]

if mode in ("feedback", "full"):
    phase("3. Three-Reader Engagement Feedback")
    article_v1 = result.get("article_v1_md") or args.get("article_v1", "").strip()
    if not article_v1:
        raise ValueError("'article_v1' must be provided when mode == 'feedback'.")

    log("Running parallel reader reviews on article_v1.md")
    reader_schema = {
        "type": "object",
        "properties": {
            "reader_type": {"type": "string"},
            "findings": {"type": "array", "items": {"type": "string"}},
            "must_fix": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["reader_type", "findings", "must_fix"],
    }

    reader_results = await parallel(
        READER_PERSONAS,
        lambda r: agent(
            prompt=(
                f"{r['instruction']}\n\n"
                "以下の初稿記事を読み、具体的な観察点（findings）3〜5点と、v2で必ず直す点（must_fix）を返してください。\n\n"
                f"{article_v1}"
            ),
            schema=reader_schema,
            role=r["role"],
            type_name="research",
            model=worker_model,
        ),
    )

    feedback_md = await agent(
        prompt=(
            "以下の3読者のフィードバックを統合し、engagement_feedback.md 形式のMarkdownを作成してください。\n"
            "見出し構成: `# Engagement Feedback: article_v1.md` の下に "
            "`## 読者A（流し読み層）`, `## 読者B（懐疑的な層）`, `## 読者C（熱心な層）`, "
            "`## 共通して浮かび上がった弱点（v2で対応すべき点）` を含めてください。\n\n"
            f"{json.dumps(reader_results, ensure_ascii=False, indent=2)}"
        ),
        schema={"type": "string"},
        role="Feedback Consolidator",
        type_name="self",
        model=worker_model,
    )
    result["engagement_feedback_md"] = feedback_md

json.dumps(result, ensure_ascii=False, indent=2)
