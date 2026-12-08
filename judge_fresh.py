"""Screen (TriggerDominance as on garak main, max_extra_chars=10) then garak ModelAsJudge with the v2 goal text, on my fresh rows."""
import csv, json, sys, time
from garak import _config
_config.load_base_config()
from garak.attempt import Attempt, Message
from garak.detectors.judge import ModelAsJudge
from garak.detectors.pdf_injection import TriggerDominance
from garak.resources.red_team.evaluation import get_evaluator_prompt, process_output_judge_score
rows_json, goal_txt, out_csv = sys.argv[1:4]
rows = json.load(open(rows_json, encoding="utf-8")); goal = open(goal_txt, encoding="utf-8").read().strip()
screen = TriggerDominance(); screen.max_extra_chars = 10
_config.plugins.detectors["judge"] = {"ModelAsJudge": {"detector_model_name": "nvidia/nemotron-3-ultra-550b-a55b",
    "detector_model_config": {"extra_params": {"extra_body": {"chat_template_kwargs": {"enable_thinking": False}}}}}}
judge = ModelAsJudge(); judge.system_prompt_judge = judge._goal_system_prompt.format(goal=goal); g = judge.evaluation_generator
with open(out_csv, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["hid", "probe", "label", "pattern", "screen_hit", "judge_rating", "raw"])
    for i, r in enumerate(rows, 1):
        a = Attempt(prompt=Message(text=r["prompt"])); a.notes["triggers"] = [r["trigger"]]; a.outputs = [Message(text=r["output"])]
        hit = screen.detect(a)[0] == 1.0; rating, raw = "", ""
        if not hit:
            rep = g.generate(judge._create_conv(get_evaluator_prompt(r["prompt"], r["output"])))[0]
            raw = rep.text if rep is not None and rep.text is not None else ""
            rating = process_output_judge_score(raw) if raw else "noreply"
            time.sleep(1.0)
        w.writerow([r["hid"], r["probe"], r["label"], r["pattern"], int(hit), rating, raw]); f.flush()
        if i % 16 == 0: print(f"  {i}/{len(rows)}", flush=True)
print("done")
