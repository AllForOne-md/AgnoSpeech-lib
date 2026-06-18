# agnospeech

Privacy-preserving text minimization for hate speech detection, as an
installable Python library. CPU-only, no LLM, no hate-word lexicon.

## The holistic editor (primary)

The recommended path is the **holistic editor**: a lexicon-free, LLM-free text
minimizer. It learns from your own rows which tokens carry the task signal and
which are author-identifying, redacts direct identifiers through a *readable
placeholder renderer*, and keeps only the evidence. It is the single path for
both plain text and CSV/tabular work — it does **not** depend on the legacy
L0–L3 dial.

```python
import agnospeech as ag

# Plain strings in / edited strings out (order preserved)
ag.transform_texts(
    ["John from Boston is the worst", "lovely day in Paris"],
    labels=["1", "0"],          # optional: sharpens task-evidence learning
    authors=None,               # optional: sharpens author-risk learning
)

# Rows in -> HolisticResult (output_csv, detected schema, summary, previews)
result = ag.transform_csv(rows)            # rows: list[dict]
result.output_csv                          # CSV string + edited_text column

# CSV string in / out — the frontend/API front door
csv_out = ag.transform_csv_text(csv_string)
```

> Corpus-level by design: passing `labels`/`authors` lets it *learn* what to
> keep vs. drop. With neither, it degrades gracefully to deterministic PII
> redaction + low-evidence trimming.

The newest readable-placeholder renderer is exported directly:

```python
from agnospeech import ReadablePlaceholderRenderer, HolisticConfig, transform_rows
```

## Evaluation

```python
scorecard = ag.evaluate("corpus.csv")   # ID,author,text,hs -> dict
# F1, static/adaptive attacker accuracy, trade-off, curve, bootstrap dominance
```

## Legacy: the tiered L0–L3 dial

The original **tiered privatization** mechanism predates the holistic editor. It
is kept for reproducibility of the trade-off study; prefer the holistic
functions above for new work.

| Level | Name | What it does | Knob |
|-------|------|--------------|------|
| `L0` | raw | untouched baseline | — |
| `L1` | redact | redact direct identifiers | — |
| `L2` | distill | distill the harm rationale, drop the rest | `l2_window` |
| `L3` | rewrite | DP-grounded rewrite | `intensity` |

```python
ag.privatize("text", level="L2", l2_window=2)      # legacy, per-string
ag.privatize_many(["a", "b"], level="L1")          # legacy, batch
```

## Install

```bash
pip install -e .            # core, CPU-only
pip install -e ".[dev]"     # + pytest, ruff
pip install -e ".[heavy]"   # + transformers/torch/presidio/gliner drop-ins
```

Requires Python ≥ 3.11. Core deps: numpy, scipy, scikit-learn (CPU-only).
The optional `heavy` extra adds the event drop-ins (transformers/torch/presidio/gliner);
the optional `data` extra adds pandas for dataframe helpers.

> This is the standalone `agnospeech` Python library. It also backs the
> [AgnoSpeech workbench](https://github.com/AllForOne-md/AgnoSpeech) (desktop +
> web app); install it there with `pip install agnospeech` once published, or
> from source here.

## CLI

```bash
agnospeech --help        # privatize / transform / evaluate subcommands
```

## Using from a frontend

`transform_csv_text` (CSV string in/out), `transform_texts` (list in/out), and
`evaluate` (returns a plain dict) are the API-friendly entry points — wrap them
in any web server (FastAPI/Flask) and the JSON-serializable results go straight
to the client. Pure CPU, writes no files, safe inside a request handler.

## Tests

```bash
pytest
```

## Honesty discipline

- L3 output is **DP-grounded**, never "differentially private".
- The self-attack stop is a calibrated stopping rule, never a certificate.
- Privacy is closed-world attribution — an upper-bias (optimistic) estimate.
- The adaptive attacker is the default headline, not the static one.

MIT licensed.
