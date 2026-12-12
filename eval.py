import json
from datetime import date
from difflib import SequenceMatcher
from core import CLIENTS, extract

found = expected = predicted = owners = dues = 0
for case in json.load(open("eval_data.json")):
    pred = extract(case["transcript"], CLIENTS[case["client"]], date.fromisoformat(case["date"]))
    expected += len(case["items"])
    predicted += len(pred)
    for gold in case["items"]:
        score = lambda p: SequenceMatcher(None, p["task"].lower(), gold["task"].lower()).ratio()
        best = max(pred, key=score, default=None)
        if best and score(best) >= 0.5:
            pred.remove(best)
            found += 1
            owners += best["owner"] == gold["owner"]
            dues += best["due"] == gold["due"]
        else:
            print("MISSED:", gold["task"])
    for p in pred:
        print("EXTRA:", p["task"])

print(f"Recall {found}/{expected}, precision {found}/{predicted}, owners {owners}/{found}, dates {dues}/{found}")
