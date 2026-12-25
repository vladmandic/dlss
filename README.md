# dlss

Standalone PyTorch implementation of DLSS-style video processing pipelines, extracted from [SD.Next](https://github.com/vladmandic/sdnext).

Three composable stages, selected with `--ops` (any order, any combination):

- **`n` — NeuralRender**: temporal denoise, sharpening and detail enhancement (`DLSSNeuralRender.safetensors`)
- **`f` — FrameGen**: frame interpolation / frame-rate up-conversion (`DLSSFrameGen.safetensors`)
- **`s` — SuperRes**: neural upscaling (`DLSSSuperRes.safetensors`)

Models are hosted on HuggingFace at [`SD-Next/DLSS`](https://huggingface.co/SD-Next/DLSS) and are downloaded automatically on first use into `models/`.

## Example

**Sample input** (`sample/input.mp4`):

[![Input](https://github.com/user-attachments/assets/f1adb7de-5cc9-4b06-a499-cf7dd885509e)](https://github.com/user-attachments/assets/f1adb7de-5cc9-4b06-a499-cf7dd885509e)

**Full chain output** (`sample/output.mp4`, NeuralRender -> FrameGen -> SuperRes):

[![Output](https://github.com/user-attachments/assets/d0fa20d1-bb31-4bd0-8e8d-187643a6d45c)](https://github.com/user-attachments/assets/d0fa20d1-bb31-4bd0-8e8d-187643a6d45c)

## Requirements

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) (package manager)
- NVIDIA GPU with CUDA (optional — everything also runs on CPU, just slower)

## Setup

```bash
# create virtual environment (.venv) and install the project + dependencies
uv sync
```

This creates `.venv`, installs `torch`, `av`, `opencv-python-headless`, `rich`, `safetensors`, `huggingface-hub`, `numpy` and registers the `dlss` command.

## Usage

Defaults: input `sample/input.mp4`, output `sample/output.mp4`, ops `nsf`.

```bash
# process the bundled sample with all stages
uv run dlss

# or, with the venv activated
dlss --input sample/input.mp4 --output sample/output.mp4
```

Common options:

```bash
# only super-resolve (2x upscale)
dlss --ops s --vsr-scale 2.0 --output out-2x.mp4

# interpolate to 4x frame rate
dlss --ops f --fg-factor 4

# full chain on CPU
dlss --ops nfs --device cpu --max-frames 100

# 4K-friendly encoding options
dlss --device cuda --crf 35
```

Run `dlss --help` for all options.

### Models

- Models are auto-downloaded from HuggingFace (`SD-Next/DLSS`) into `models/` when missing.
- Point to a custom model location with `--model-dir` or individual `--nr-model` / `--fg-model` / `--vsr-model` paths.

## Development

```bash
# run all pipeline test cases on the sample video
# (produces sample/output_nr.mp4, output_fg.mp4, output_vsr.mp4 and output.mp4)
uv run test.py

# lint
uv run ruff check .
uv run ruff check . --fix

# format check
uv run ruff format --check .
```

## Project layout

```
dlss.py      # CLI entry point (also the `dlss` console command)
src/         # pipeline library
  nr_*       # NeuralRender: model, features, GPU ops, temporal session
  fg_*       # FrameGen: model, GPU ops, pipeline
  vsr_*      # SuperRes: model, GPU ops, temporal session
sample/      # sample input video (output.mp4 is written here by default)
models/      # downloaded safetensors (gitignored)
```