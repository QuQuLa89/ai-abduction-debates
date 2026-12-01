#!/usr/bin/env python3
"""Create a new article directory scaffold under contents/.

Usage:
    python scripts/scaffold_article.py <kebab-case-slug> [--title TITLE] [--hypothesis HYPOTHESIS] [--axes AXES]
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENTS = ROOT / "contents"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def build_templates(slug: str, title: str, hypothesis: str, axes: str) -> dict[str, str]:
    display_title = title or f"[{slug}] 仮タイトル"
    display_hypothesis = hypothesis or "（ここに異分野結合による検証可能な仮説を記述）"
    display_axes = axes or "（観点1 ／ 観点2 ／ 観点3）"

    debate = (
        f"# Debate: {display_title}\n\n"
        f"## 仮説\n\n"
        f"> {display_hypothesis}\n\n"
        f"討論の観点: {display_axes}\n\n"
        f"---\n\n"
        f"## 1. 懐疑派の評価（要約）\n\n- \n\n"
        f"## 2. 楽観派の評価（要約）\n\n- \n\n"
        f"## 3. 専門家の評価（要約）\n"
        f"**選定した専門家像**: \n\n- \n\n"
        f"---\n\n"
        f"## 対立点（意見が割れた箇所）\n\n"
        f"| 論点 | 懐疑派 | 楽観派 | 専門家 |\n"
        f"|---|---|---|---|\n"
        f"| | | | |\n\n"
        f"## 合意点（複数ペルソナが一致した箇所）\n\n- \n\n"
        f"## 結論（暫定）\n\n"
    )

    v1 = (
        f"# {display_title}\n\n"
        f"## 導入\n\n\n"
        f"## 本論\n\n\n"
        f"## 結論\n\n"
    )

    feedback = (
        "# Engagement Feedback: article_v1.md\n\n"
        "## 読者A（流し読み層）\n\n- \n\n"
        "## 読者B（懐疑的な層）\n\n- \n\n"
        "## 読者C（熱心な層）\n\n- \n\n"
        "---\n\n"
        "## 共通して浮かび上がった弱点（v2で対応すべき点）\n\n1. \n"
    )

    v2 = v1

    return {
        "debate.md": debate,
        "article_v1.md": v1,
        "engagement_feedback.md": feedback,
        "article_v2.md": v2,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold a new ai-abduction-debates article folder.")
    parser.add_argument("slug", help="Article slug in kebab-case (lowercase letters, digits, hyphens)")
    parser.add_argument("--title", default="", help="Draft article title")
    parser.add_argument("--hypothesis", default="", help="Core cross-disciplinary hypothesis")
    parser.add_argument("--axes", default="", help="Debate evaluation axes")
    parser.add_argument("--timestamp", default="", help="Optional YYYYMMDD-HHMMSS prefix (defaults to now)")
    args = parser.parse_args()

    if not SLUG_RE.match(args.slug):
        print(f"Error: slug '{args.slug}' must be kebab-case (a-z, 0-9, single hyphens).", file=sys.stderr)
        return 1

    ts = args.timestamp or datetime.now().strftime("%Y%m%d-%H%M%S")
    folder_name = f"{ts}_{args.slug}"
    target_dir = CONTENTS / folder_name

    if target_dir.exists():
        print(f"Error: directory already exists: {target_dir}", file=sys.stderr)
        return 1

    target_dir.mkdir(parents=True, exist_ok=False)
    for filename, content in build_templates(args.slug, args.title, args.hypothesis, args.axes).items():
        (target_dir / filename).write_text(content, encoding="utf-8")

    print(f"Created article scaffold: {target_dir.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
