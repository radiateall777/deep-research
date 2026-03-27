#!/usr/bin/env python3
"""
Generate research reports for LiveResearchBench dataset using qwen3-max.

Usage:
    python generate_reports_qwen.py --output-dir results/vanilla_qwen3-max
    python generate_reports_qwen.py --output-dir results/vanilla_qwen3-max --limit 5  # test with 5 questions first
    python generate_reports_qwen.py --output-dir results/vanilla_qwen3-max --resume     # resume interrupted run
"""

import os
import sys
import time
import argparse
import logging
from pathlib import Path
from datasets import Dataset
from openai import OpenAI
from dotenv import load_dotenv

project_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(project_dir, '.env'))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert research analyst. Given a research question, produce a comprehensive, well-structured research report.

Requirements:
- Use clear sections and subsections with markdown headers
- Include relevant data, statistics, and facts
- Use numbered inline citations throughout the text (e.g., [1], [2], [3]) to attribute claims, data, and quotes to specific sources
- At the end of the report, include a "Sources" or "References" section listing all cited sources in numbered order, with title, author/publisher, year, and URL where available
- Every factual claim, statistic, or data point MUST have a corresponding numbered citation
- Use tables or comparison charts for quantitative comparisons
- Provide analysis and insights, not just information
- Write in a professional, academic tone
- The report should be thorough (2000-4000 words)"""


def load_dataset_from_arrow(arrow_path: str):
    """Load dataset from local arrow file."""
    dataset = Dataset.from_file(arrow_path)
    logger.info(f"Loaded {len(dataset)} questions from {arrow_path}")
    return dataset


def generate_report(client: OpenAI, question: str, model: str = "qwen3-max", max_retries: int = 3) -> str:
    """Call qwen3-max to generate a research report for a given question."""
    for attempt in range(max_retries):
        try:
            completion = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": question},
                ],
                extra_body={"enable_search": True}
            )
            return completion.choices[0].message.content
        except Exception as e:
            logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt < max_retries - 1:
                wait = 2 ** (attempt + 1)
                logger.info(f"Retrying in {wait}s...")
                time.sleep(wait)
            else:
                logger.error(f"All {max_retries} attempts failed")
                raise
    return ""


def main():
    parser = argparse.ArgumentParser(description="Generate research reports using qwen3-max")
    parser.add_argument("--arrow-file", type=str,
                        default="../LiveResearchBench/data/test/data-00000-of-00001.arrow",
                        help="Path to the arrow dataset file")
    parser.add_argument("--output-dir", type=str, default="results/vanilla_qwen3-max",
                        help="Output directory for generated reports")
    parser.add_argument("--model", type=str, default="qwen3-max", help="Model name")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of questions (for testing)")
    parser.add_argument("--resume", action="store_true", help="Skip already generated reports")

    args = parser.parse_args()

    arrow_path = Path(args.arrow_file)
    if not arrow_path.is_absolute():
        arrow_path = Path(__file__).parent / arrow_path
    
    if not arrow_path.exists():
        logger.error(f"Arrow file not found: {arrow_path}")
        sys.exit(1)

    output_dir = Path(args.output_dir)
    if not output_dir.is_absolute():
        output_dir = Path(__file__).parent / output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    client = OpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    dataset = load_dataset_from_arrow(str(arrow_path))

    questions = list(dataset)
    if args.limit:
        questions = questions[:args.limit]

    existing = set()
    if args.resume:
        for f in output_dir.glob("qid_*_report.md"):
            qid = f.stem.replace("qid_", "").replace("_report", "")
            existing.add(qid)
        if existing:
            logger.info(f"Resume mode: found {len(existing)} existing reports, will skip them")

    total = len(questions)
    success = 0
    failed = 0

    for i, item in enumerate(questions):
        qid = item["qid"]
        question = item.get("question_no_placeholder") or item.get("question", "")

        if qid in existing:
            logger.info(f"[{i+1}/{total}] Skipping {qid} (already exists)")
            success += 1
            continue

        logger.info(f"[{i+1}/{total}] Generating report for {qid}...")
        logger.info(f"  Question: {question[:100]}...")

        try:
            report = generate_report(client, question, model=args.model)

            report_path = output_dir / f"qid_{qid}_report.md"
            report_path.write_text(report, encoding="utf-8")

            success += 1
            logger.info(f"  Saved: {report_path.name} ({len(report)} chars)")
        except Exception as e:
            failed += 1
            logger.error(f"  Failed for {qid}: {e}")

        if i < total - 1:
            time.sleep(1)

    logger.info(f"\n{'='*60}")
    logger.info(f"Generation complete!")
    logger.info(f"  Total: {total} | Success: {success} | Failed: {failed}")
    logger.info(f"  Output dir: {output_dir}")
    logger.info(f"{'='*60}")


if __name__ == "__main__":
    main()
