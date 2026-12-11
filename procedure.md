Run these from `C:\workspace\AIagent\TechDocCreator\source\ai-agent-base`. I haven't run any of this against real Google Cloud, so the first run may need small fixes.

**Step 1 – Google Cloud preparation (one time, in the Cloud Console)**
1. Pick or create a GCP project and enable the **Vertex AI API**.
2. Create two Cloud Storage buckets, for example `myagent-learning` and `myagent-dev-only`. The second is for discomfort reports, so restrict its access to developers.
3. Make sure your Google account has the roles **Vertex AI User** and **Storage Object Admin** on those buckets.

**Step 2 – Install the tools**
1. Install Python 3 and the Google Cloud CLI if you don't have them.
2. Run `setup.bat`. It creates `.venv`, installs the packages, and turns off gcloud usage reporting. It ends with "Setup complete."

**Step 3 – Log in to Google**
```
gcloud auth application-default login
```

**Step 4 – Edit `config\agent.ini`**
- `project`: your GCP project ID.
- `bucket` and `dev_bucket`: the two bucket names from Step 1.
- `location` and the two model names can stay as they are, if those models are available in your project.
- `[users]`: for each user, list the learning categories they may see, or `*` for all.
- `user`: the default user. It must be one of the names under `[users]`.

**Step 5 – Upload learning data**
Put text files in the learning bucket under a category folder. For example:
```
gsutil cp my_style.txt gs://myagent-learning/learning/style/
gsutil cp my_notes.txt gs://myagent-learning/learning/knowhow/
```
The folder name is the category that `[users]` refers to.

**Step 6 – Start the agent (interactive)**
```
.venv\Scripts\python agent.py
```
You get a `> ` prompt. Try these:
```
> /daily_comment 今日は顧客訪問を3件行いました。
```
1. It asks `Send data to Vertex AI? [Y/N]`. Answer `y`.
2. The result streams out.
3. It then asks for a review. Press Enter to confirm, type a note to save an evaluation, or type `r <text>` to report a discomfort.

Other commands:
```
> /meeting_summary @C:\path\minutes.txt
> /mode non-interactive
> /mode interactive
> /quit
```
Typing a wrong command lists the available tasks.

**Step 7 – Run without prompts (non-interactive)**
1. Put one command per line in `requests.txt`, for example `/daily_comment ...`.
2. Set `confirm_before_send=no` in the ini if you don't want the Y/N prompt.
3. Run:
```
.venv\Scripts\python agent.py -i requests.txt -m non-interactive -u reporter > out.txt
```
`-u reporter` runs it as that user, so only that user's categories are sent to the model.

**If something fails**
- **Authentication error:** repeat Step 3.
- **Model or location not found:** change `model`, `light_model` or `location` in the ini to ones your project can use.
- **`no access: <name>`:** that user isn't listed under `[users]`.