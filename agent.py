"""AI agent base. Tasks = prompts/*.txt, access scope = [users], mode switch = /mode."""
import argparse, configparser, json, sys, time
from pathlib import Path

ROOT = Path(__file__).parent
MODES = ("interactive", "non-interactive")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-i", "--input", help="request file (default: stdin)")
    ap.add_argument("-m", "--mode", choices=MODES)
    ap.add_argument("-u", "--user")
    ap.add_argument("-c", "--config", default=str(ROOT / "config" / "agent.ini"))
    a = ap.parse_args()
    cfg = configparser.ConfigParser()
    cfg.read(a.config, encoding="utf-8")
    g, mode = cfg["google"], a.mode or cfg["agent"]["mode"]
    user = a.user or cfg["agent"]["user"]
    scope = cfg["users"].get(user)
    if scope is None:
        sys.exit(f"no access: {user}")
    cats = {c.strip() for c in scope.split(",")}
    tasks = {p.stem: p.read_text(encoding="utf-8") for p in (ROOT / "prompts").glob("*.txt")}

    from google import genai
    from google.cloud import storage
    ai = genai.Client(vertexai=True, project=g["project"], location=g["location"])
    gcs = storage.Client(project=g["project"])
    data = None

    def learning():
        # out-of-scope data is never sent to the model (masking)
        nonlocal data
        if data is None:
            data = "\n\n".join(
                f"[{b.name}]\n{b.download_as_text()}"
                for b in gcs.bucket(g["bucket"]).list_blobs(prefix="learning/")
                if not b.name.endswith("/") and ("*" in cats or b.name.split("/")[1] in cats))
        return data

    def log(bucket, kind, **rec):
        gcs.bucket(bucket).blob(f"{kind}/{time.strftime('%Y%m%d_%H%M%S')}.json").upload_from_string(
            json.dumps({"user": user, **rec}, ensure_ascii=False))

    model = [g["model"]]
    ask = cfg["agent"].getboolean("confirm_before_send", True)

    def run(task, text):
        nonlocal ask
        if ask:
            if input("Send data to Vertex AI? [Y/N] ").strip().lower() != "y":
                return None
            ask = False
        out = []
        try:
            for c in ai.models.generate_content_stream(
                    model=model[0], contents=text,
                    config={"system_instruction": f"{tasks[task]}\n\n{learning()}"}):
                print(c.text or "", end="", flush=True)
                out.append(c.text or "")
        except Exception as e:
            # usage limit (429) on the strong model: stay on the light model
            if getattr(e, "code", 0) != 429 or out or model[0] == g["light_model"]:
                raise
            model[0] = g["light_model"]
            print(f"limit exceeded: switched to {model[0]}")
            return run(task, text)
        print()
        return "".join(out)

    def lines():
        if a.input:
            yield from Path(a.input).read_text(encoding="utf-8").splitlines()
            return
        while True:
            try:
                yield input("> " if mode == "interactive" else "")
            except EOFError:
                return

    for line in lines():
        cmd, _, arg = line.strip().partition(" ")
        if not cmd:
            continue
        if cmd == "/quit":
            break
        if cmd == "/mode":
            if arg in MODES:
                mode = arg
            else:
                print(f"mode: {' | '.join(MODES)}")
            continue
        if cmd[1:] not in tasks:
            print(f"task: {', '.join('/' + t for t in tasks)}")
            continue
        text = Path(arg[1:]).read_text(encoding="utf-8") if arg.startswith("@") else arg
        try:
            result = run(cmd[1:], text)
        except Exception as e:
            print(f"error: {e}")
            continue
        if result is None:
            print("canceled")
        elif mode == "interactive":
            # Enter = confirmed, "r <text>" = report discomfort, other text = evaluation note
            r = input("review (Enter=ok, r <text>=discomfort, <text>=note): ").strip()
            if r[:2] == "r " or r == "r":
                log(g["dev_bucket"], "discomfort", task=cmd[1:], request=text, result=result, note=r[2:])
            else:
                log(g["bucket"], "eval", task=cmd[1:], note=r or "ok")


if __name__ == "__main__":
    main()
