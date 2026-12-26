"""Render the shared aggregate tables. No individual predictions or training inputs required."""
from pathlib import Path
from html import escape
import csv

ROOT = Path(__file__).resolve().parent
INK, MUTED, TEAL, RUST = "#142e43", "#476174", "#006e62", "#ac441f"


def read(name):
    with (ROOT / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class Figure:
    def __init__(self, height, title, subtitle):
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 {height}" '
            f'width="1040" height="{height}" font-family="Arial,sans-serif" role="img">',
            f'<title>{escape(title)}</title>']
        self.box(0, 0, 1040, height, "#f5f8f8", 14)
        self.box(34, 30, 16, 5, TEAL)
        self.label(61, 38, "COLLABORATIVE RESEARCH    /    PRELIMINARY RESULTS", 15, TEAL, 700)
        self.label(34, 82, title, 32, INK, 700)
        self.label(35, 117, subtitle, 18, MUTED)

    def label(self, x, y, text, size=18, color=INK, weight=400, align="start"):
        self.items.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                          f'font-weight="{weight}" text-anchor="{align}">{escape(text)}</text>')

    def box(self, x, y, w, h, color, radius=0):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
                          f'fill="{color}" rx="{radius}"/>')

    def save(self, name):
        (ROOT / name).write_text("\n".join(self.items + ["</svg>"]), encoding="utf8")


def overview(rows):
    chart = Figure(1174, "25 baselines across three prediction tasks",
                   "Each entry is a median over fixed test splits. Compare models within each column.")
    fields = ["accuracy_pct", "mae_gain_pct", "edit_similarity_pct"]
    labels = ["Choice accuracy", "MAE reduction", "Edit similarity"]
    counts = [682, 537, 41]
    chart.label(35, 171, "MODEL", 16, MUTED, 700)
    for j, field in enumerate(fields):
        x = 310 + 237*j
        chart.label(x+106, 158, labels[j], 19, INK, 700, "middle")
        chart.label(x+106, 182, f"{counts[j]} splits", 16, MUTED, 400, "middle")
        values = [float(r[field]) for r in rows]
        for i, value in enumerate(values):
            y = 214 + 35*i
            if j == 0:
                chart.label(35, y+6, rows[i]["model"], 18)
            top = value == max(values)
            shade = (value-min(values))/(max(values)-min(values))
            bg = "#fbe7df" if value < 0 else ["#e9eff2","#dae9e9","#c4dfdc","#a7d4cb"][int(3.99*shade)]
            chart.box(x, y-15, 213, 31, TEAL if top else bg, 4)
            chart.label(x+106, y+6, f"{value:.2f}%", 18,
                        "white" if top else RUST if value < 0 else INK, 700 if top else 400, "middle")
    chart.label(35, 1110, "Dark cells mark the highest displayed median, including ties. Rust indicates higher error than the baseline.", 17, MUTED)
    chart.label(35, 1142, "MAE reduction is relative to a training-set constant. Edit similarity measures agreement with human responses.", 16, MUTED)
    chart.save("overview.svg")


def breakdown(rows):
    chart = Figure(500, "A lower error on one task can hide a loss on another",
                   "Median MAE reduction against a training-set constant. Values below zero indicate worse predictions.")
    chart.label(35, 158, "SELECTED MODEL", 15, MUTED, 700)
    chart.label(720, 158, "REGRESSION", 15, TEAL, 700, "end")
    chart.label(860, 158, "ALLOCATION", 15, RUST, 700, "end")
    chart.label(1003, 158, "WINS / 537", 15, INK, 700, "end")
    chart.box(520, 176, 1, 223, "#637a83")
    chart.label(520, 166, "0", 15, MUTED, 400, "middle")
    for i, r in enumerate(rows):
        y = 196 + i*46
        chart.label(35, y+6, r["model"], 18)
        for j, field in enumerate(["regression_gain_pct", "allocation_gain_pct"]):
            v = float(r[field])
            color = [TEAL, RUST][j]
            chart.box(520+min(0,v)*16, y-12+j*14, abs(v)*16, 10, color, 2)
            chart.label(720+j*140, y+6, f"{v:+.2f}%", 18, color, 700, "end")
        chart.label(1003, y+6, r["improved_splits"], 18, INK, 700, "end")
    chart.label(35, 442, "Regression: 469 splits     /     Allocation: 68 splits     /     Wins count strict improvements over the constant.", 17, MUTED)
    chart.label(35, 473, "Each task family has its own median. The pooled median cannot be recovered by averaging these two values.", 16, MUTED)
    chart.save("breakdown.svg")


if __name__ == "__main__":
    full, subset = read("summary.csv"), read("selected.csv")
    assert len(set(r["model"] for r in full)) == len(full) == 25
    assert {r["model"] for r in subset} <= {r["model"] for r in full}
    overview(full)
    breakdown(subset)

