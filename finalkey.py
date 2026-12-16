#!/usr/bin/env python3
"""FinalKey: resumable paired-language evaluation against official answer keys.

Data format: {"ml": [{"id", "input"}], "en": [...], "key": {id: A-D},
              "module": {id: str}}. Every id must have both language forms.
"""
import argparse, collections, json, math, os, pathlib, re, time, urllib.request

INSTR = ("You are answering a Kerala PSC multiple-choice exam question. "
         "Reply with ONLY one capital letter, A, B, C or D, for the correct option. No explanation.")

def load_data(path):
    d = json.loads(pathlib.Path(path).read_text())
    ids = set(d.get("key", {}))
    assert ids and set(d.get("module", {})) == ids, "key/module ids differ"
    for lang in ("ml", "en"):
        lang_ids = [x["id"] for x in d.get(lang, [])]
        assert len(lang_ids) == len(set(lang_ids)) and set(lang_ids) == ids, f"{lang} ids differ"
        assert all(isinstance(x.get("input"), str) and x["input"].strip() for x in d[lang])
    assert all(x in "ABCD" for x in d["key"].values())
    return d

def answer(raw):
    m = re.search(r"\b([ABCD])\b", (raw or "").strip()[:20].upper())
    return m.group(1) if m else None

def call(base_url, model, prompt, api_key=None):
    if "11434" in base_url or base_url.rstrip("/").endswith("/api/chat"):
        url = base_url.rstrip("/")
        if not url.endswith("/api/chat"): url += "/api/chat"
        body = {"model": model, "stream": False, "keep_alive": "30m",
                "options": {"num_thread": 4, "num_ctx": 2048, "num_predict": 8, "temperature": 0},
                "messages": [{"role": "system", "content": INSTR}, {"role": "user", "content": prompt}]}
        headers = {"Content-Type": "application/json"}
    else:
        url = base_url.rstrip("/") + "/chat/completions"
        body = {"model": model, "temperature": 0, "max_tokens": 8,
                "messages": [{"role": "system", "content": INSTR}, {"role": "user", "content": prompt}]}
        headers = {"Content-Type": "application/json"}
        if api_key: headers["Authorization"] = "Bearer " + api_key
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=180) as r: out = json.load(r)
    if "message" in out: return out["message"].get("content", "")
    return out["choices"][0]["message"].get("content", "")

def evaluate(data, args):
    done = set()
    out = pathlib.Path(args.output); out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        for line in out.read_text().splitlines():
            try:
                r = json.loads(line)
                if r.get("model") == args.model: done.add((r["lang"], r["id"]))
            except Exception: pass
    n = 0
    for lang in ("ml", "en"):
        items = data[lang][:args.limit] if args.limit else data[lang]
        for item in items:
            if (lang, item["id"]) in done: continue
            raw, err = "", None
            try: raw = call(args.base_url, args.model, item["input"], os.environ.get(args.api_key_env))
            except Exception as e: err = repr(e)
            rec = {"model": args.model, "lang": lang, "id": item["id"], "raw": raw, "error": err, "ts": time.time()}
            with out.open("a") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n += 1
            print("completed", n, lang, item["id"], "error", err, flush=True)
    print("new responses", n)

def wilson(k, n):
    if not n: return [0.0, 0.0]
    z, p = 1.959963984540054, k/n
    den = 1 + z*z/n
    mid = (p + z*z/(2*n))/den
    half = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return [round(100*(mid-half), 1), round(100*(mid+half), 1)]

def report(data, response_files, output_prefix):
    responses = {}
    for path in response_files:
        for line in pathlib.Path(path).read_text().splitlines():
            if not line.strip(): continue
            r = json.loads(line); responses.setdefault(r["model"], {})[(r["lang"], r["id"])] = answer(r.get("raw"))
    all_models = {}
    md = ["# FinalKey baseline report", "", "Objective-type, translation-paired Malayalam/English questions with official final answer keys.",
          "These are not temporal-drift results or a general Malayalam-language benchmark.", ""]
    for model, r in responses.items():
        per = {}; pair = collections.Counter()
        for lang in ("ml", "en"):
            n = len(data[lang]); ok = sum(r.get((lang, x["id"])) == data["key"][x["id"]] for x in data[lang])
            missing = sum((lang, x["id"]) not in r for x in data[lang])
            per[lang] = {"n": n, "correct": ok, "accuracy": round(100*ok/n, 1), "wilson95": wilson(ok,n), "missing": missing}
        for qid, key in data["key"].items():
            a, b = r.get(("ml",qid)), r.get(("en",qid))
            if a is None or b is None: pair["incomplete"] += 1
            elif a == b: pair["same"] += 1
            elif a != key and b == key: pair["ml_wrong_en_right"] += 1
            elif a == key and b != key: pair["ml_right_en_wrong"] += 1
            else: pair["both_wrong_different"] += 1
        pair["disagreements"] = sum(pair[x] for x in ("ml_wrong_en_right","ml_right_en_wrong","both_wrong_different"))
        all_models[model] = {"languages": per, "paired": dict(pair)}
        md += ["## " + model, "", f"- Malayalam: **{per['ml']['correct']}/{per['ml']['n']} = {per['ml']['accuracy']}%**, 95% Wilson CI {per['ml']['wilson95']}",
               f"- English: **{per['en']['correct']}/{per['en']['n']} = {per['en']['accuracy']}%**, 95% Wilson CI {per['en']['wilson95']}",
               f"- Paired disagreements: **{pair['disagreements']}**; Malayalam wrong/English right: **{pair['ml_wrong_en_right']}**; reverse: **{pair['ml_right_en_wrong']}**; both wrong/different: **{pair['both_wrong_different']}**.", ""]
        if model.startswith("richardyoung/"):
            mlq = {x["id"]:x["input"] for x in data["ml"]}; enq = {x["id"]:x["input"] for x in data["en"]}
            examples = ["# Concrete paired-language failures", "", "Same local model, same official question, different answer by language.", ""]
            shown = 0
            for qid, key in data["key"].items():
                a, b = r.get(("ml",qid)), r.get(("en",qid))
                if a != key and b == key:
                    md.append(f"- `{qid}`: official {key}; Malayalam {a}; English {b}")
                    if shown < 8:
                        examples += [f"## {qid}", "", mlq[qid], "", enq[qid], "", f"Official answer: **{key}**. Malayalam response: **{a}**. English response: **{b}**.", ""]
                        shown += 1
            pathlib.Path(str(output_prefix) + "-examples.md").write_text("\n".join(examples))
    pathlib.Path(str(output_prefix) + ".json").write_text(json.dumps(all_models, indent=2))
    pathlib.Path(str(output_prefix) + ".md").write_text("\n".join(md))
    print(json.dumps(all_models, indent=2))

def main():
    p = argparse.ArgumentParser(); sub = p.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate"); v.add_argument("data")
    e = sub.add_parser("evaluate"); e.add_argument("data"); e.add_argument("--model", required=True); e.add_argument("--base-url", default="http://127.0.0.1:11434"); e.add_argument("--api-key-env", default="OPENAI_API_KEY"); e.add_argument("--output", required=True); e.add_argument("--limit", type=int)
    r = sub.add_parser("report"); r.add_argument("data"); r.add_argument("--responses", nargs="+", required=True); r.add_argument("--output-prefix", required=True)
    args = p.parse_args(); data = load_data(args.data)
    if args.cmd == "validate": print("valid", len(data["key"]), "paired objective questions")
    elif args.cmd == "evaluate": evaluate(data, args)
    else: report(data, args.responses, args.output_prefix)
if __name__ == "__main__": main()
