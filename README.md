# ai-agent-base

Customizable AI agent base on Google Cloud (Vertex AI + Cloud Storage). Spec: `TechDocCreator\finalized`.

## Setup
1. `setup.bat`
2. `gcloud auth application-default login`
3. Edit `config\agent.ini` (project, buckets, users).
4. Put learning data in `gs://<bucket>/learning/<category>/*.txt`.

## Run
```
.venv\Scripts\python agent.py [-i requests.txt] [-m interactive|non-interactive] [-u user]
```
Input lines (console or `-i` file):

| Line | Meaning |
|---|---|
| `/<task> <text>` or `/<task> @file` | Run a task |
| `/mode interactive` / `/mode non-interactive` | Switch mode at any time (both directions) |
| `/quit` | Exit |

- interactive: after each result, a review is asked and saved to `eval/` (Enter = ok). `r <text>` reports discomfort to the developer-only bucket.
- non-interactive: no prompts; results go to stdout.

## Settings (`[agent]` in `config\agent.ini`)
| Key | Meaning |
|---|---|
| `mode` | Start mode |
| `user` | Default user |
| `confirm_before_send` | `yes` = ask Y/N once before data is first sent to Vertex AI |
| `disable_telemetry` | `yes` = `setup.bat` turns off gcloud usage reporting |

The code itself sends no telemetry. Confirm that Vertex AI data use (training) is off in your Google Cloud terms; the tool cannot check this.

## Customize
- Model: `model` (strong) is used first. On a usage-limit error (429) the agent switches to `light_model` for the rest of the session.
- Task: add `prompts\<name>.txt` (usable as `/<name>`).
- Access: `[users]` in `config\agent.ini` lists the learning categories per user; others are not sent to the model.
