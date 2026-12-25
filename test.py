"""Test runner: runs the DLSS pipeline on sample/input.mp4 in four configurations.

Produces (in sample/):
- output_nr.mp4   : NeuralRender only (--ops n)
- output_fg.mp4   : FrameGen only   (--ops f)
- output_vsr.mp4  : SuperRes only   (--ops s)
- output.mp4      : full chain      (--ops nsf)

Usage:
    uv run test.py [--sample-dir sample] [--max-frames N]
"""

import argparse
import pathlib
import sys
import time

from rich import print as rp

import dlss

SAMPLE_DIR = pathlib.Path(__file__).resolve().parent / "sample"
INPUT_FILE = SAMPLE_DIR / "input.mp4"

# (output filename, ops sequence, description)
CASES = [
    ("output_nr.mp4", "n", "NeuralRender"),
    ("output_fg.mp4", "f", "FrameGen"),
    ("output_vsr.mp4", "s", "SuperRes"),
    ("output.mp4", "nsf", "NeuralRender -> FrameGen -> SuperRes"),
]


def run(dlss_module, cli_args: list[str]) -> None:
    """Run the dlss CLI with the given argv-style arguments and validate the output."""
    sys.argv = ["dlss", *cli_args]
    args = dlss_module.parse_args()
    dlss_module.dlss(args)
    output = pathlib.Path(args.output)
    if not output.exists() or output.stat().st_size == 0:
        raise RuntimeError(f"output was not produced: {output}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the DLSS pipeline test cases on sample/input.mp4")
    parser.add_argument("--sample-dir", type=str, default=str(SAMPLE_DIR), help="Directory containing input.mp4 and receiving outputs")
    parser.add_argument("--max-frames", type=int, default=0, help="Max input frames to process (0 = all)")
    args = parser.parse_args()

    sample_dir = pathlib.Path(args.sample_dir)
    input_file = sample_dir / "input.mp4"
    if not input_file.exists():
        rp(f"[red]Input file does not exist:[/red] {input_file}")
        return 1

    results = []
    for output_name, ops, description in CASES:
        output = sample_dir / output_name
        rp(f"[bold cyan]{output_name}[/bold cyan]: --ops {ops} ({description})")
        cli_args = [
            "--input", str(input_file),
            "--output", str(output),
            "--ops", ops,
        ]
        if args.max_frames > 0:
            cli_args += ["--max-frames", str(args.max_frames)]
        t_start = time.perf_counter()
        run(dlss, cli_args)
        elapsed = time.perf_counter() - t_start
        results.append((output_name, ops, output.stat().st_size, elapsed))

    rp("[bold green]All test cases passed:[/bold green]")
    for output_name, ops, size, elapsed in results:
        rp(f"  {output_name:<16} --ops {ops:<4} {size / (1024 * 1024):.2f} MiB  {elapsed:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
