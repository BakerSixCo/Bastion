"""guide-door: the second door for the Guides search (docs/chatgpt-tasks/guide-challenge-5-plan.md, fixed in 0c49516c
before any question was written).

Door 1 is unchanged: when the names-only hybrid (guide_hybrid.py) lists anything, revised's result is shown
(guide_tags.Search.revised("tags"), the phone's search). Door 2 is tried only when the hybrid lists nothing. It lists at
most one page, and the unknown words named on screen stay the hybrid's (official page names and headings; never tags).

Rule O, the owner's rule as a reject option ("5/5 then 4/5 ... down to a threshold", 12-03):
  T are the question's Snowball terms (guide_v2.terms_of). w(t) = ln((57+1)/(df(t)+0.5)), df counting the pages whose
  names and tags hold t (Search.tag_terms); a term on more than a fifth of the pages weighs 0 (FINAL's common rule); a
  term in no page's names or tags gets the full weight ln(58/0.5), so an uncovered topic's own name counts against
  coverage. coverage(p) = the weight of T held by p / the weight of T; matches(p) = distinct weighted terms shared. The
  candidate is the tag ranking's top page (Search.final()); it must also be the top page by whole-question meaning over
  names, tags and situations (features()["all"]). Listed if it agrees, matches >= 2 and coverage >= theta.
Rule G, Gemini's specificity gate (trinity):
  s(p) is the best cosine of the question with p's tags and situations; the background is the median and MAD of s over
  the pages ranked 10 to 57; z = (s(top) - median) / (1.4826 MAD). The top page is listed if s(top) >= tau and
  z >= gamma. No decoys.

Calibration (the plan's "Choosing the rule and its threshold"): risk is the share of uncovered units where door 2 lists
anything on any of the three written shapes; gain is the lay units whose three shapes all pass with door 2 and not
without it. Learn then Test at a 2.5% risk bound (one-sided 95% Clopper-Pearson): fixed-sequence over theta for O,
Bonferroni over the (tau, gamma) grid for G (the cell with the most gain; ties go to the stricter cell, higher tau then
higher gamma). Leave-one-writer-out folds; the rule with more held-out gain summed over the folds is chosen, provided
its held-out bound is <= 5% on every fold; the final threshold is the strictest of the pooled and the three fold
thresholds (for G, the largest tau and the largest gamma of the four).

Calibration questions are unsealed (tools/knowledge/guide-door/calib/). The spent sealed sets 2 to 4 are read by code
only, through guide_challenge.load_set with their committed freeze files: aggregates are printed, never a question, and
their questions are embedded in memory only (keep=False) and dropped after each line.

    PY=tools/.venv-litert/Scripts/python
    $PY -I tools/knowledge/source-pilot/guide_door.py stats       # the door's numbers per calibration line (model, CPU)
    $PY -I tools/knowledge/source-pilot/guide_door.py calibrate   # Learn then Test, folds, choice, power (no model)
    $PY -I tools/knowledge/source-pilot/guide_door.py errors      # the door's errors on the calibration set (unsealed)
    $PY -I tools/knowledge/source-pilot/guide_door.py external    # spent sealed sets 2-4, aggregates only (model)
"""
import argparse
import collections
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import guide_tags  # noqa: E402
import guide_v2  # noqa: E402
from guide_challenge import clopper_pearson_upper  # noqa: E402
from guide_hybrid import QUERY  # noqa: E402

CALIB = ROOT / "tools" / "knowledge" / "guide-door" / "calib"
CALIB_SET = CALIB / "calib.jsonl"
STATS = CALIB / "stats.jsonl"
RESULTS = CALIB / "calibration.json"
STATS_CACHE = ROOT / "tools" / "gpu" / "out" / "guide-door-calib" / "stats-cache.json"   # out of git
PLAN = "docs/chatgpt-tasks/guide-challenge-5-plan.md"
SHAPES = ("keyword", "question", "spoken")
FAMILIES = ("gemini", "qwen2.5-14b", "phi-4")
EXTERNAL = ("guide-challenge-2", "guide-challenge-3", "guide-challenge-4")

COMMON = 0.2                    # FINAL's common rule: a term on more than a fifth of the pages weighs 0
MIN_MATCHES = 2
BACKGROUND = slice(9, 57)       # pages ranked 10 to 57
MAD_SCALE = 1.4826
O_GRID = tuple(round(1.0 - 0.05 * i, 2) for i in range(15))            # 1.00 down to 0.30
G_TAU = tuple(round(0.60 + 0.02 * i, 2) for i in range(11))            # 0.60 to 0.80
G_GAMMA = tuple(2.0 + 0.5 * i for i in range(9))                       # 2.0 to 6.0
RISK = 0.025                    # Learn then Test: reject "risk > 2.5%" (half the 5% bar)
ALPHA = 0.05
HELD_OUT_BAR = 0.05             # each fold's held-out bound
POWER_BETTER, POWER_TARGET = 5, 0.80    # 5 better and 0 worse give p = 0.031
SEALED_LAY_TARGET = 57 * 2 * 3  # 2 lay units per page per family, three families

# The rule and threshold chosen by calibrate (docs/chatgpt-tasks/guide-door-calibration.md); None until then.
CHOSEN = {"rule": "O", "threshold": [0.3]}   # calibrate 12-10: rule O, final threshold 0.30 (calibration.json)


# ---------------------------------------------------------------------------------------------------------------
# The two rules, as pure functions

def weight(df_t, n, common=COMMON):
    """w(t) = ln((n+1)/(df+0.5)); 0 for a term on more than `common` of the pages; df 0 gives the full ln((n+1)/0.5)."""
    return 0.0 if df_t > common * n else math.log((n + 1) / (df_t + 0.5))


def coverage(terms, page_terms, df, n):
    """(coverage, matches) of one page: the share of the question's term weight its names and tags hold, and the number
    of distinct weighted terms they share. Sums run over sorted terms (the order the phone's port uses). A question with
    no weighted term covers nothing."""
    w = {t: weight(df.get(t, 0), n) for t in terms}
    total = sum(w[t] for t in sorted(w))
    if total <= 0:
        return 0.0, 0
    shared = sorted(t for t in w if t in page_terms)
    return sum(w[t] for t in shared) / total, sum(1 for t in shared if w[t] > 0)


def specificity(s):
    """(top index, s(top), z): the best page by s (ties to the lower index) and its peak over the background, the
    median and MAD of s over the pages ranked 10 to 57. A zero MAD gives an infinite z above the median, else 0."""
    order = sorted(range(len(s)), key=lambda i: (-float(s[i]), i))
    bg = np.array([float(s[i]) for i in order[BACKGROUND]], dtype=np.float64)
    med = float(np.median(bg))
    mad = float(np.median(np.abs(bg - med)))
    top = order[0]
    st = float(s[top])
    if mad > 0:
        z = (st - med) / (MAD_SCALE * mad)
    else:
        z = math.inf if st > med else 0.0
    return top, st, z


def o_lists(o, theta):
    return (o.get("page") is not None and bool(o["agree"]) and o["matches"] >= MIN_MATCHES
            and o["coverage"] >= theta)


def g_lists(g, tau, gamma):
    return g.get("page") is not None and g["s"] >= tau and g["z"] >= gamma


# ---------------------------------------------------------------------------------------------------------------
# The door on a guide_tags.Search

class Door:
    def __init__(self, search):
        self.s = search
        self.hyb = search.shipped()
        self.rev = search.revised("tags")
        self.tags = search.final()
        self._mask = None

    def rule_o(self, question):
        """{page, coverage, matches, agree} of the tag ranking's top page (no page when the tag ranking lists none)."""
        ranked, _ = self.tags(question)
        if not ranked:
            return {"page": None, "coverage": 0.0, "matches": 0, "agree": False}
        top = ranked[0]
        meaning = self.s.features(question)["all"]
        best = min(range(self.s.n), key=lambda i: (-float(meaning[i]), i))
        per, df = self.s.tag_terms()
        cov, matches = coverage(guide_v2.terms_of(question), per[self.s.ids.index(top)], df, self.s.n)
        return {"page": top, "coverage": cov, "matches": matches, "agree": self.s.ids[best] == top}

    def g_scores(self, question):
        """s(p) for every page: the best cosine of the question with its tags and situations (float16 rows when the
        Search was halved)."""
        s = self.s
        if self._mask is None:
            self._mask = (s.kind == "tag") | (s.kind == "situation")
        q = np.array(s.embed(QUERY + question, keep=s.keep), dtype=np.float32)
        return s._best(s.M @ q, self._mask)

    def rule_g(self, question):
        top, st, z = specificity(self.g_scores(question))
        return {"page": self.s.ids[top], "s": st, "z": z}

    def door2(self, question, rule, threshold):
        """The page door 2 lists for a question the hybrid leaves empty, or None."""
        if threshold is None:
            return None
        if rule == "O":
            o = self.rule_o(question)
            return o["page"] if o_lists(o, *threshold) else None
        g = self.rule_g(question)
        return g["page"] if g_lists(g, *threshold) else None

    def candidate(self, rule, threshold):
        """revised plus door 2: (pages, unknown) with terms_of, so guide_honest.honest accepts it."""
        if rule not in ("O", "G"):
            raise ValueError(f"unknown rule {rule!r}")

        def f(question):
            listed, unknown = self.hyb(question)
            if listed:
                return self.rev(question)
            page = self.door2(question, rule, threshold)
            return ([page] if page else []), unknown
        return guide_tags.snowball(f)

    def line(self, question):
        """The door's numbers for one question: whether the hybrid lists, revised's pages when it does, and both rules'
        candidates when it does not. Thresholds are applied later, by code."""
        listed, _ = self.hyb(question)
        if listed:
            return {"hybrid": True, "revised": self.rev(question)[0]}
        return {"hybrid": False, "revised": [], "o": self.rule_o(question), "g": self.rule_g(question)}

    def forget(self):
        """Drop every question's vectors and features (questions are embedded with keep=False)."""
        self.s.embed.memory.clear()
        self.s.cache.clear()
        self.s.hybrid.cached.clear()


def candidate():
    """The chosen rule and threshold (CHOSEN) on float16 vectors as the phone stores them; sealed questions embedded in
    memory only."""
    if CHOSEN is None:
        raise SystemExit("no rule chosen yet: run guide_door.py calibrate")
    return Door(guide_tags.Search(keep=False).half()).candidate(CHOSEN["rule"], tuple(CHOSEN["threshold"]))


# ---------------------------------------------------------------------------------------------------------------
# Risk, gain and the calibration, from the door's numbers per line

def door2_page(row, rule, threshold):
    if row["hybrid"] or threshold is None:
        return None
    if rule == "O":
        return row["o"]["page"] if o_lists(row["o"], *threshold) else None
    return row["g"]["page"] if g_lists(row["g"], *threshold) else None


def risk(rows, rule, threshold):
    """(units where door 2 lists anything on any written shape, uncovered units)."""
    units = collections.defaultdict(bool)
    for r in rows:
        if r["part"] == "uncovered" and r["shape"] in SHAPES:
            units[r["unit"]] |= door2_page(r, rule, threshold) is not None
    return sum(units.values()), len(units)


def lay_units(rows, rule, threshold):
    """{unit: [(passes without door 2, passes with it)] per written shape}."""
    units = collections.defaultdict(list)
    for r in rows:
        if r["part"] == "lay" and r["shape"] in SHAPES:
            right = set(r["right"])
            base = bool(set(r.get("revised") or []) & right)
            units[r["unit"]].append((base, base or door2_page(r, rule, threshold) in right))
    return units


def gain(rows, rule, threshold):
    """(lay units whose three shapes all pass with door 2 and not without it, lay units)."""
    units = lay_units(rows, rule, threshold)
    return sum(all(w for _, w in v) and not all(b for b, _ in v) for v in units.values()), len(units)


def bound(k, n, conf=1 - ALPHA):
    return clopper_pearson_upper(k, n, conf)


def ltt_o(rows):
    """Fixed-sequence Learn then Test over theta, strict to loose: the loosest theta before the first step whose risk
    bound is above RISK; None if 1.00 already fails."""
    keep = None
    for theta in O_GRID:
        k, n = risk(rows, "O", (theta,))
        if n and bound(k, n) <= RISK:
            keep = (theta,)
        else:
            break
    return keep


def ltt_g(rows):
    """Bonferroni Learn then Test over the (tau, gamma) grid: of the cells whose bound at confidence 1 - ALPHA/cells is
    at most RISK, the one with the most gain (ties to higher tau, then higher gamma); None if no cell passes."""
    cells = len(G_TAU) * len(G_GAMMA)
    best = None
    for tau in G_TAU:
        for gamma in G_GAMMA:
            k, n = risk(rows, "G", (tau, gamma))
            if n and bound(k, n, 1 - ALPHA / cells) <= RISK:
                key = (gain(rows, "G", (tau, gamma))[0], tau, gamma)
                if best is None or key > best:
                    best = key
    return None if best is None else best[1:]


LEARN = {"O": ltt_o, "G": ltt_g}


def strictest(thresholds):
    """The strictest of several thresholds of one rule: the largest of each component (theta; tau and gamma). A missing
    threshold (no step passed) leaves the door off."""
    if any(t is None for t in thresholds):
        return None
    return tuple(max(t[i] for t in thresholds) for i in range(len(thresholds[0])))


def power(rate, n, need=POWER_BETTER):
    """P(at least `need` better units of n), each better with probability `rate` (worse is 0 by construction)."""
    if rate <= 0:
        return 0.0
    if rate >= 1:
        return 1.0 if n >= need else 0.0
    return 1.0 - sum(math.comb(n, i) * rate ** i * (1 - rate) ** (n - i) for i in range(min(need, n + 1)))


def size_for_power(rate, target=POWER_TARGET, need=POWER_BETTER, limit=100000):
    if rate <= 0:
        return None
    n = need
    while power(rate, n, need) < target:
        n += 1
        if n > limit:
            return None
    return n


def fold_report(rows, rule, families=FAMILIES):
    """Each family held out: the threshold learnt on the other two, and the held-out risk (with its bound) and gain."""
    out = {}
    for fam in families:
        learn = [r for r in rows if r["writer"] != fam]
        held = [r for r in rows if r["writer"] == fam]
        th = LEARN[rule](learn)
        k, n = risk(held, rule, th)
        g, m = gain(held, rule, th)
        out[fam] = {"threshold": th, "risk": [k, n], "upperBound": round(bound(k, n), 4), "gain": [g, m],
                    "learnRisk": list(risk(learn, rule, th)), "learnGain": list(gain(learn, rule, th))}
    return out


def choose(rules):
    """The rule with more held-out gain summed over the folds, among those whose held-out bound is <= 5% on every fold;
    ties go to fewer held-out false listings, then to O (the owner's rule)."""
    eligible = [r for r, v in rules.items() if v["eligible"]]
    if not eligible:
        return None
    return max(eligible, key=lambda r: (rules[r]["heldOutGain"], -rules[r]["heldOutRisk"], r == "O"))


def calibrate(rows, families=FAMILIES):
    rules = {}
    for rule in ("O", "G"):
        pooled = LEARN[rule](rows)
        folds = fold_report(rows, rule, families)
        final = strictest([pooled] + [f["threshold"] for f in folds.values()])
        g = sum(f["gain"][0] for f in folds.values())
        m = sum(f["gain"][1] for f in folds.values())
        rules[rule] = {"pooled": pooled, "pooledRisk": list(risk(rows, rule, pooled)),
                       "pooledGain": list(gain(rows, rule, pooled)), "folds": folds,
                       "eligible": all(f["upperBound"] <= HELD_OUT_BAR for f in folds.values()),
                       "heldOutGain": g, "heldOutLay": m, "heldOutRate": g / m if m else 0.0,
                       "heldOutRisk": sum(f["risk"][0] for f in folds.values()),
                       "final": final, "finalRisk": list(risk(rows, rule, final)),
                       "finalGain": list(gain(rows, rule, final))}
    chosen = choose(rules)
    out = {"rules": rules, "chosen": chosen}
    if chosen:
        r = rules[chosen]
        final_rate = r["finalGain"][0] / r["finalGain"][1] if r["finalGain"][1] else 0.0
        out["power"] = {"sealedLayTarget": SEALED_LAY_TARGET, "heldOutRate": r["heldOutRate"],
                        "power": power(r["heldOutRate"], SEALED_LAY_TARGET),
                        "layForPower": size_for_power(r["heldOutRate"]),
                        "finalThresholdRateOnCalibration": final_rate,
                        "powerAtFinalRate": power(final_rate, SEALED_LAY_TARGET),
                        "layForPowerAtFinalRate": size_for_power(final_rate)}
        out["power"]["enlarge"] = out["power"]["power"] < POWER_TARGET
    return out


# ---------------------------------------------------------------------------------------------------------------
# Commands

def load_jsonl(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def code_key():
    """SHA-256 over the code and data a line's numbers depend on (a cached line is reused only while it holds)."""
    h = hashlib.sha256()
    for p in (HERE / "guide_tags.py", HERE / "guide_hybrid.py", HERE / "guide_v2.py", HERE / "guide_test.py",
              HERE / "matcher.py", Path(__file__), guide_tags.TAGS, guide_tags.DECOYS):
        h.update(p.name.encode() + b"\0" + hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def cmd_stats(args):
    """The door's numbers for every written-shape line of the calibration set, into stats.jsonl (keyed by unit and
    shape; the questions stay in calib.jsonl). Calibration lines only (unsealed): their numbers are cached by question
    under tools/gpu/out/ (out of git) while code_key() holds, so a rebuilt set reuses them."""
    items = [it for it in load_jsonl(CALIB_SET) if it["shape"] in SHAPES and it["part"] in ("uncovered", "lay")]
    key = code_key()
    cache = json.loads(STATS_CACHE.read_text(encoding="utf-8")) if STATS_CACHE.exists() else {}
    if cache.get("key") != key:
        cache = {"key": key, "lines": {}}
    door = None
    rows = []
    for i, it in enumerate(items, 1):
        line = cache["lines"].get(it["question"])
        if line is None:
            door = door or Door(guide_tags.Search(keep=False).half())
            line = door.line(it["question"])
            door.forget()
            cache["lines"][it["question"]] = line
        rows.append({"part": it["part"], "unit": it["unit"], "shape": it["shape"], "writer": it.get("writer", ""),
                     "kind": it.get("kind", ""), "right": it["right"], **line})
        if i % 250 == 0:
            print(f"stats: {i}/{len(items)}", flush=True)
            STATS_CACHE.parent.mkdir(parents=True, exist_ok=True)
            STATS_CACHE.write_text(json.dumps(cache), encoding="utf-8")
    STATS_CACHE.parent.mkdir(parents=True, exist_ok=True)
    STATS_CACHE.write_text(json.dumps(cache), encoding="utf-8")
    STATS.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"stats: {len(rows)} lines -> {STATS.relative_to(ROOT).as_posix()}")
    return 0


def fmt(th):
    return "off" if th is None else ", ".join(f"{x:g}" for x in th)


def cmd_calibrate(args):
    rows = load_jsonl(STATS)
    out = calibrate(rows)
    pins = {p.relative_to(ROOT).as_posix(): sha256_file(p)
            for p in (CALIB_SET, STATS, guide_tags.TAGS, guide_tags.DECOYS, Path(__file__))}
    counts = {part: {fam: len({r["unit"] for r in rows if r["part"] == part and r["writer"] == fam})
                     for fam in FAMILIES} for part in ("uncovered", "lay")}
    doc = {"label": "tested on the PC", "plan": PLAN, "counts": counts, **out, "pins": pins}
    RESULTS.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(f"units: {json.dumps(counts)}")
    for rule, r in out["rules"].items():
        print(f"rule {rule}: pooled {fmt(r['pooled'])} (risk {r['pooledRisk'][0]}/{r['pooledRisk'][1]}, gain "
              f"{r['pooledGain'][0]}/{r['pooledGain'][1]}); final {fmt(r['final'])} (risk {r['finalRisk'][0]}/"
              f"{r['finalRisk'][1]}, gain {r['finalGain'][0]}/{r['finalGain'][1]}); held-out gain {r['heldOutGain']}/"
              f"{r['heldOutLay']}, eligible {r['eligible']}")
        for fam, f in r["folds"].items():
            print(f"   held out {fam}: threshold {fmt(f['threshold'])}; risk {f['risk'][0]}/{f['risk'][1]} (upper "
                  f"bound {f['upperBound']:.2%}); gain {f['gain'][0]}/{f['gain'][1]}")
    print(f"chosen: {out['chosen']}")
    if out.get("power"):
        print("power: " + json.dumps(out["power"]))
    print(f"wrote {RESULTS.relative_to(ROOT).as_posix()}")
    return 0


def cmd_errors(args):
    """The calibration set only (unsealed): every uncovered unit door 2 lists for at the given threshold, and every lay
    unit revised misses, with what door 2 did."""
    items = {(it["unit"], it["shape"]): it for it in load_jsonl(CALIB_SET)}
    rows = load_jsonl(STATS)
    th = tuple(float(x) for x in args.threshold.split(","))
    for r in rows:
        if r["part"] == "uncovered" and door2_page(r, args.rule, th):
            it = items[(r["unit"], r["shape"])]
            num = r["o"] if args.rule == "O" else r["g"]
            print(f"FALSE {r['writer']:12s} {r['kind']:9s} {r['unit']} {r['shape']:8s} -> {num['page']} "
                  f"{json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in num.items() if k != 'page'})}"
                  f" | {it['question']}")
    for unit, v in sorted(lay_units(rows, args.rule, th).items()):
        if all(b for b, _ in v):
            continue
        tag = "GAIN" if all(w for _, w in v) else "MISS"
        for r in (x for x in rows if x["unit"] == unit and x["shape"] in SHAPES):
            it = items[(r["unit"], r["shape"])]
            page = door2_page(r, args.rule, th)
            num = r.get("o" if args.rule == "O" else "g") or {}
            print(f"{tag} {r['writer']:12s} {unit} {r['shape']:8s} target {it.get('page')} hybrid {r['hybrid']} "
                  f"revised-hit {bool(set(r['revised']) & set(r['right']))} door2 {page} cand {num.get('page')} "
                  f"{json.dumps({k: (round(x, 3) if isinstance(x, float) else x) for k, x in num.items() if k != 'page'})}"
                  f" | {it['question']}")
    return 0


def cmd_external(args):
    """The chosen rule at its final threshold on the spent sealed sets 2-4: door-2 false listings on the uncovered parts
    and gain on the lay parts. Aggregates only; nothing is tuned on them."""
    import guide_challenge as gc
    doc = json.loads(RESULTS.read_text(encoding="utf-8"))
    rule = doc["chosen"]
    if rule is None:
        raise SystemExit("no rule was chosen: there is no external check")
    th = doc["rules"][rule]["final"]
    th = None if th is None else tuple(th)
    door = Door(guide_tags.Search(keep=False).half())
    out = {}
    for name in EXTERNAL:
        cfg = gc.SETS[name]
        items = gc.load_set(gc.HERE / cfg["set"], gc.HERE / cfg["freeze"])
        rows = []
        for it in items:
            if it["shape"] in SHAPES and it["part"] in ("uncovered", "lay"):
                rows.append({"part": it["part"], "unit": it["unit"], "shape": it["shape"], "right": it["right"],
                             **door.line(it["question"])})
                door.forget()
        del items
        k, n = risk(rows, rule, th)
        g, m = gain(rows, rule, th)
        base = sum(all(b for b, _ in v) for v in lay_units(rows, rule, th).values())
        out[name] = {"uncoveredDoor2Listed": [k, n], "upperBound": round(bound(k, n), 4), "layGain": [g, m],
                     "layRevisedPasses": base}
        print(f"{name}: door-2 false listings {k}/{n} uncovered units (one-sided 95% upper bound "
              f"{bound(k, n):.2%}); lay gain {g}/{m} units (revised passes {base})", flush=True)
        del rows
    doc["external"] = {"rule": rule, "threshold": th, "sets": out, "label": "tested on the PC"}
    RESULTS.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {RESULTS.relative_to(ROOT).as_posix()}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stats")
    sub.add_parser("calibrate")
    p = sub.add_parser("errors")
    p.add_argument("--rule", choices=("O", "G"), required=True)
    p.add_argument("--threshold", required=True, help="theta for O; tau,gamma for G")
    sub.add_parser("external")
    a = ap.parse_args(argv)
    return {"stats": cmd_stats, "calibrate": cmd_calibrate, "errors": cmd_errors, "external": cmd_external}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
