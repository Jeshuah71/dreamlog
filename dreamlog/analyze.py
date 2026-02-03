import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

OUTPUT_DIR = Path("output")

# Small weird motif dictionary (expandable)
MOTIFS = {
    "water": ["water", "ocean", "river", "lake", "rain", "flood"],
    "teeth": ["tooth", "teeth", "dentist"],
    "flying": ["fly", "flying", "float", "levitate"],
    "chase": ["chase", "run", "escape", "hide"],
    "school": ["school", "class", "exam", "teacher"],
    "mirror": ["mirror", "reflection"],
    "shadow": ["shadow", "dark figure"],
    "stairs": ["stairs", "elevator", "hallway"],
    "phone": ["phone", "text", "call"],
    "animal": ["dog", "cat", "wolf", "snake", "bird", "spider"],
}

POSITIVE = {"beautiful", "safe", "calm", "funny", "love", "happy"}
NEGATIVE = {"scared", "fear", "panic", "blood", "dead", "cry", "trapped", "nightmare"}

def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()

def detect_motifs(text: str):
    found = set()
    t = normalize(text)
    for motif, words in MOTIFS.items():
        for w in words:
            if w in t:
                found.add(motif)
                break
    return sorted(found)

def surreal_score(text: str) -> float:
    t = normalize(text)
    words = re.findall(r"[a-z']+", t)
    length = max(1, len(words))
    rare_bonus = sum(1 for w in words if len(w) >= 9) / length
    mood = (sum(1 for w in words if w in NEGATIVE) - sum(1 for w in words if w in POSITIVE)) / length
    # A silly scoring formula that "feels" like science
    score = 50 + 40 * rare_bonus + 60 * mood
    return round(max(0, min(100, score)), 2)

def fake_interpretation(motifs, score):
    if not motifs:
        return "The subconscious refused to render symbols today. This is statistically suspicious."
    core = motifs[0]
    if score > 70:
        return f"High surreal density detected. The '{core}' motif suggests your brain is debugging reality in production."
    if score > 40:
        return f"Moderate dream weirdness. The '{core}' motif indicates emotional caching and memory re-indexing."
    return f"Low anomaly dream. The '{core}' motif suggests stable firmware and unusually cooperative neurons."

def analyze_entries(entries, top_n=10):
    motif_counts = Counter()
    entry_rows = []

    cooccur = defaultdict(Counter)

    for e in entries:
        motifs = detect_motifs(e["text"])
        score = surreal_score(e["text"])
        interp = fake_interpretation(motifs, score)
        entry_rows.append({
            "id": e["id"],
            "motifs": motifs,
            "surreal_score": score,
            "interpretation": interp,
        })

        for m in motifs:
            motif_counts[m] += 1
        for a in motifs:
            for b in motifs:
                if a != b:
                    cooccur[a][b] += 1

    top = motif_counts.most_common(top_n)
    return {
        "total_entries": len(entries),
        "top_motifs": top,
        "entries": entry_rows,
        "cooccur": {k: dict(v) for k, v in cooccur.items()},
    }

def build_dot_graph(cooccur, top_motifs):
    top_set = {m for m, _ in top_motifs}
    lines = ["graph motifs {", '  node [shape=ellipse];']
    for a in top_set:
        if a in cooccur:
            for b, w in cooccur[a].items():
                if b in top_set and a < b and w > 0:
                    lines.append(f'  "{a}" -- "{b}" [label="{w}"];')
    lines.append("}")
    return "\n".join(lines)

def write_outputs(result):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # JSON
    (OUTPUT_DIR / "motifs.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

    # DOT graph
    dot = build_dot_graph(result["cooccur"], result["top_motifs"])
    (OUTPUT_DIR / "motif_graph.dot").write_text(dot, encoding="utf-8")

    # Markdown report
    lines = []
    lines.append("# Dream Log Compiler Report\n")
    lines.append(f"Total entries: **{result['total_entries']}**\n")
    lines.append("## Top motifs\n")
    for m, c in result["top_motifs"]:
        lines.append(f"- **{m}**: {c}")
    lines.append("\n## Entries\n")
    for e in result["entries"]:
        lines.append(f"### {e['id']}")
        lines.append(f"- Motifs: {', '.join(e['motifs']) if e['motifs'] else 'none'}")
        lines.append(f"- Surreal score: {e['surreal_score']}")
        lines.append(f"- Interpretation: {e['interpretation']}\n")

    (OUTPUT_DIR / "report.md").write_text("\n".join(lines), encoding="utf-8")
