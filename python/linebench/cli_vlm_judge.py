#!/usr/bin/env python3
"""
CLI for running VLM judge on detector results.

Usage:
    # Judge a single result directory
    python -m linebench.cli_vlm_judge --results results/run_smoke/wedding --out judgment.json

    # Specify provider and model
    python -m linebench.cli_vlm_judge --results results/run_smoke/wedding --provider openai --model gpt-4o
"""
import argparse
import json
import sys
from pathlib import Path

from linebench.vlm_judge import VLMJudge


def find_base_image(folder: Path) -> Path | None:
    """Find the base image in a folder."""
    # Look for common base image names
    for name in ["base.png", "base.jpg", "base.jpeg"]:
        p = folder / name
        if p.exists():
            return p

    # Fallback: find any image that's not an overlay
    for p in folder.iterdir():
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            if "overlay" not in p.name.lower():
                return p
    return None


def find_overlay_images(folder: Path) -> dict[str, Path]:
    """Find overlay images in a folder."""
    overlays = {}
    for p in folder.iterdir():
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            if "overlay" in p.name.lower():
                # Extract model name from filename
                # Example: lsd_overlay.png -> lsd
                model_name = p.stem.replace("_overlay", "").replace("-overlay", "")
                overlays[model_name] = p
    return overlays


def load_metrics(folder: Path) -> dict[str, dict]:
    """Load metrics from JSON files in the folder."""
    metrics = {}
    for p in folder.iterdir():
        if p.suffix == ".json":
            try:
                data = json.loads(p.read_text())
                if isinstance(data, dict) and "metrics" in data:
                    model_name = p.stem
                    metrics[model_name] = data["metrics"]
            except Exception:
                continue
    return metrics


def main():
    parser = argparse.ArgumentParser(
        description="Run VLM judge on line/junction detector results"
    )
    parser.add_argument("--results", required=True, help="Path to results directory")
    parser.add_argument("--out", help="Output JSON path (default: <results>/vlm_judgment.json)")
    parser.add_argument(
        "--provider",
        choices=["anthropic", "openai"],
        default="anthropic",
        help="VLM provider (default: anthropic)",
    )
    parser.add_argument(
        "--model", help="Model name (default: claude-3-5-sonnet-20241022 or gpt-4o)"
    )
    parser.add_argument("--api-key", help="API key (or use ANTHROPIC_API_KEY/OPENAI_API_KEY env)")
    args = parser.parse_args()

    results_dir = Path(args.results)
    if not results_dir.exists():
        print(f"Error: Results directory not found: {results_dir}", file=sys.stderr)
        sys.exit(1)

    # Find base image and overlays
    base_image = find_base_image(results_dir)
    if not base_image:
        print(f"Error: No base image found in {results_dir}", file=sys.stderr)
        sys.exit(1)

    overlay_images = find_overlay_images(results_dir)
    if not overlay_images:
        print(f"Error: No overlay images found in {results_dir}", file=sys.stderr)
        sys.exit(1)

    # Load metrics if available
    metrics = load_metrics(results_dir)

    print(f"Found base image: {base_image.name}")
    print(f"Found {len(overlay_images)} overlay(s): {', '.join(overlay_images.keys())}")
    if metrics:
        print(f"Loaded metrics for: {', '.join(metrics.keys())}")

    # Initialize judge
    try:
        judge = VLMJudge(provider=args.provider, model=args.model, api_key=args.api_key)
    except ValueError as e:
        print(f"Error initializing VLM judge: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Using {judge.provider} model: {judge.model}")

    # Run judgment
    print("Running VLM judgment...")
    try:
        judgment = judge.judge(base_image, overlay_images, metrics)
    except Exception as e:
        print(f"Error running VLM judgment: {e}", file=sys.stderr)
        import traceback

        traceback.print_exc()
        sys.exit(1)

    # Output results
    output = judge.to_manifest_format(judgment)
    out_path = Path(args.out) if args.out else results_dir / "vlm_judgment.json"
    out_path.write_text(json.dumps(output, indent=2))

    print(f"\nJudgment saved to: {out_path}")
    print(f"\nSummary: {judgment.summary}")
    print(f"\nDetails:")
    for detail in judgment.details:
        print(f"  - {detail}")
    if judgment.rankings:
        print(f"\nRankings:")
        sorted_rankings = sorted(judgment.rankings.items(), key=lambda x: x[1])
        for model, rank in sorted_rankings:
            print(f"  {rank}. {model}")


if __name__ == "__main__":
    main()
