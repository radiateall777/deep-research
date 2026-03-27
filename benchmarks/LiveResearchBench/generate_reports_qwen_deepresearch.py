#!/usr/bin/env python3
"""
Generate research reports for LiveResearchBench using Qwen Deep Research.

This uses the qwen-deep-research model (Qwen's deep research product) which
performs autonomous web search and multi-step reasoning, as a baseline comparison
against vanilla qwen3-max and the EDR deep research system.

Usage:
    python generate_reports_qwen_deepresearch.py --limit 3           # test with 3 questions
    python generate_reports_qwen_deepresearch.py --resume            # resume interrupted run
    python generate_reports_qwen_deepresearch.py --resume --limit 80 # full run
"""

import os
import sys
import time
import argparse
import logging
from pathlib import Path
from datasets import Dataset
from dotenv import load_dotenv

project_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(project_dir, '.env'))

import dashscope

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

API_KEY = os.getenv('DASHSCOPE_API_KEY')

STEP2_FOLLOWUP = (
    "Please proceed with a comprehensive and thorough research covering all aspects "
    "mentioned in the question. Include specific data, statistics, and comparisons "
    "with numbered inline citations [1], [2], etc. and a full References section at the end."
)


def load_dataset_from_arrow(arrow_path: str):
    dataset = Dataset.from_file(arrow_path)
    logger.info(f"Loaded {len(dataset)} questions from {arrow_path}")
    return dataset


def collect_streaming_content(responses):
    """Consume streaming responses, return the final answer content only."""
    final_content = ""
    current_phase = None

    for response in responses:
        if hasattr(response, 'status_code') and response.status_code != 200:
            code = getattr(response, 'code', 'unknown')
            msg = getattr(response, 'message', 'unknown')
            raise RuntimeError(f"API error {response.status_code}: [{code}] {msg}")

        if not (hasattr(response, 'output') and response.output):
            continue

        message = response.output.get('message', {})
        phase = message.get('phase')
        content = message.get('content', '')
        status = message.get('status')

        if phase != current_phase:
            if current_phase:
                logger.debug(f"  Phase completed: {current_phase}")
            current_phase = phase
            logger.debug(f"  Entering phase: {phase}")

        if phase == "answer" and content:
            final_content += content

        if phase == "WebResearch" and status == "WebResultFinished":
            extra = message.get('extra', {})
            sites = extra.get('deep_research', {}).get('research', {}).get('webSites', [])
            logger.info(f"    Web search done, {len(sites)} sources found")

        if status == "finished":
            if hasattr(response, 'usage') and response.usage:
                usage = response.usage
                logger.info(f"    Tokens: in={usage.get('input_tokens', 0)}, out={usage.get('output_tokens', 0)}")

    return final_content


def call_deep_research(question: str, max_retries: int = 3) -> str:
    """
    Two-step qwen-deep-research call:
      Step 1: Send question → model asks clarifying questions
      Step 2: Reply with generic follow-up → model does full deep research
    """
    for attempt in range(max_retries):
        try:
            # Step 1: query confirmation
            logger.info("    Step 1: Query confirmation...")
            messages_step1 = [{'role': 'user', 'content': question}]
            responses_step1 = dashscope.Generation.call(
                api_key=API_KEY,
                model="qwen-deep-research",
                messages=messages_step1,
                stream=True
            )
            step1_content = collect_streaming_content(responses_step1)

            if not step1_content:
                raise RuntimeError("Step 1 returned empty content")

            # Step 2: deep research with generic follow-up
            logger.info("    Step 2: Deep research...")
            messages_step2 = [
                {'role': 'user', 'content': question},
                {'role': 'assistant', 'content': step1_content},
                {'role': 'user', 'content': STEP2_FOLLOWUP},
            ]
            responses_step2 = dashscope.Generation.call(
                api_key=API_KEY,
                model="qwen-deep-research",
                messages=messages_step2,
                stream=True
            )
            step2_content = collect_streaming_content(responses_step2)

            if not step2_content:
                raise RuntimeError("Step 2 returned empty content")

            return step2_content

        except Exception as e:
            logger.warning(f"    Attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt < max_retries - 1:
                wait = min(30, 2 ** (attempt + 2))
                logger.info(f"    Retrying in {wait}s...")
                time.sleep(wait)
            else:
                raise

    return ""


def main():
    parser = argparse.ArgumentParser(description="Generate reports using Qwen Deep Research")
    parser.add_argument("--arrow-file", type=str,
                        default="../LiveResearchBench/data/test/data-00000-of-00001.arrow",
                        help="Path to the arrow dataset file")
    parser.add_argument("--output-dir", type=str, default="results/qwen_deep_research",
                        help="Output directory for generated reports")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of questions")
    parser.add_argument("--resume", action="store_true", help="Skip already generated reports")
    args = parser.parse_args()

    if not API_KEY:
        logger.error("DASHSCOPE_API_KEY not set in environment")
        sys.exit(1)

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
            logger.info(f"Resume mode: found {len(existing)} existing reports, skipping them")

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
        logger.info(f"  Question: {question[:120]}...")

        try:
            report = call_deep_research(question)

            report_path = output_dir / f"qid_{qid}_report.md"
            report_path.write_text(report, encoding="utf-8")

            success += 1
            logger.info(f"  Saved: {report_path.name} ({len(report)} chars)")
        except Exception as e:
            failed += 1
            logger.error(f"  FAILED for {qid}: {e}")

        if i < total - 1:
            time.sleep(2)

    logger.info(f"\n{'='*60}")
    logger.info(f"Qwen Deep Research generation complete!")
    logger.info(f"  Total: {total} | Success: {success} | Failed: {failed}")
    logger.info(f"  Output dir: {output_dir}")
    logger.info(f"{'='*60}")


if __name__ == "__main__":
    main()
