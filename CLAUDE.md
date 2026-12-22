# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Structured OCR pipeline: classifies PDFs as contract, maintenance report or invoice/receipt, and extracts typed fields from each using LangGraph, LangChain agents and OpenAI models. Prompts, schema field descriptions, error messages and the README are in Portuguese; keep that convention.

## Commands

Requires `uv` and Python 3.14. Copy `.env.example` to `.env` and fill in `OPENAI_API_KEY` (Langfuse keys are only needed for observability).

```powershell
uv sync                  # install dependencies
uv run python main.py    # process every file in data/raw/
```

There are no tests or linter configured.

`main.py` takes no arguments. To run a single file without overwriting the CSVs:

```powershell
uv run python -c "import asyncio; from genai.graph import compile; print(asyncio.run(compile().ainvoke({'file_paths': ['./data/raw/001_rljd.pdf']})))"
```

Both commands call the OpenAI API and incur cost.

Run from the project root: input and output paths are relative. A `main.py` run overwrites the three CSVs in `data/processed/`, which are tracked in git.

## Architecture

Two-level graph, built in `genai/graph.py`:

1. **Parent graph** (`GraphState`): `parallel_sender_node` is a conditional edge from `START` that emits one `Send` per file path, fanning out to the extraction subgraph in parallel.
2. **Extraction subgraph** (`ExtractionState`, one instance per file): keeps each file's path and text together. `ocr_agent` sends the PDF to an LLM that transcribes it to Markdown, then `classification_agent` routes to `contract_agent`, `report_agent` or `invoice_agent`.

Results leave the subgraph through `Command(graph=Command.PARENT)`, not through edges. The extraction agents write to `contract_outputs`, `report_outputs`, `invoice_outputs` or `errors` on the parent state, and the classifier does the same for files classified as `other`. These parent keys use `operator.add` reducers so parallel branches merge. `main.py` turns each output list into a CSV and prints `errors`.

Each agent lives in `genai/agents/<name>/` as `agent.py` (model, `create_agent`, node function), `prompt.py` and `schemas.py` (Pydantic `response_format`). `ocr_agent` sends the PDF as a base64 `file` block (`genai/pdf.py`); it has no `response_format` or middleware. The classifier and extractors work from its text. Models are configured per agent: a small one for classification, a stronger one for extraction.

`StructuredResponseRetryMiddleware` (`genai/middlewares/`) re-prompts the model when it returns neither a structured response nor a tool call. It only implements `awrap_model_call`, so agents must be invoked with `ainvoke`.

`JudgeMiddleware` (`genai/middlewares/judge.py`), outermost on the three extractors, has `judge_agent` check each extraction against the OCR text. On rejection it re-runs the model with the feedback, up to `max_retries` times (default 3). Only `ocr_agent` ever sees the PDF: extractors and judge work from its text, so transcription errors go undetected. Its `state_schema` (`JudgeState`) adds `document_text` and `filename`, which each node passes to `ainvoke`. The outcome is not stored in state or in the CSVs: a final rejection or a judge failure only emits a `logging.warning` and keeps the extraction.

All agents catch exceptions and record them in `errors`, so one bad file does not abort the run.

Adding a document type touches: a new agent folder, the classifier's `Literal` and prompt, its routing branch, the subgraph's nodes and `destinations`, a new output key in `GraphState`, and the CSV export in `main.py`.
