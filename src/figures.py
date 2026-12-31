"""Generate the two research figures from aggregate tables, without dependencies."""
from html import escape
from selection import DATA, design, evaluate

INK, GRAY, LINE = "#142C45", "#465C72", "#D6DFEA"
BLUE, AQUA, GOLD = "#3457A1", "#087669", "#C67B26"


def canvas(height, title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 {height}" '
            f'width="1080" height="{height}" role="img"><title>{escape(title)}</title>',
            f'<rect width="1080" height="{height}" rx="16" fill="#F7FAFD"/>']


def text(x, y, s, size=18, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial, sans-serif" '
            f'font-weight="{weight}" text-anchor="{anchor}" font-size="{size}">{escape(str(s))}</text>')


def rect(x, y, w, h, c=LINE):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'


def save(name, parts):
    (DATA / name).write_bytes(("\n".join(parts) + "\n</svg>\n").encode())


def cohort():
    cells = design()
    tasks = ["Binary choice", "Numerical regression", "Allocation", "Anagram response"]
    splits = ["single_between", "multi_between", "multi_within"]
    palette = [BLUE, AQUA, GOLD]
    matrix = [[cells.get((t, s), 0) for s in splits] for t in tasks]
    totals = list(map(sum, zip(*matrix)))
    g = canvas(390, "Expansion design by task and participant split")
    g += [text(34, 46, f"{sum(totals)} datasets across four prediction tasks", 29, INK, 700),
          text(34, 82, "Each dataset contributes one split. Bar length shows the number of datasets.", 19, GRAY)]
    for j, (label, x) in enumerate(zip(["Single · between", "Multiple · between", "Multiple · within"],
                                       [35, 367, 709])):
        g += [rect(x, 111, 16, 16, palette[j]), text(x+26, 126, f"{label}  ({totals[j]})", 18)]
    for i, (t, row) in enumerate(zip(tasks, matrix)):
        y = 168+i*53
        g.append(text(34, y+22, t, 19, INK, 600))
        x = 272
        for n, color in zip(row, palette):
            if n:
                g.append(rect(x, y, 13*n, 30, color))
                if n >= 3 and n != sum(row):
                    g.append(text(x+6.5*n, y+21, n, 17, "#FFFFFF" if color != GOLD else "#152535", 700, "middle"))
                x += 13*n
        g.append(text(x+15, y+22, sum(row), 21, INK, 700))
    save("design.svg", g)


def trajectories():
    tests, vals, winners = evaluate()
    g = canvas(615, "Validation trajectories across five rounds of model design")
    g += [text(34, 45, "Which round would validation select?", 29, INK, 700),
          text(34, 79, "Each row has its own scale. Higher points mean better performance. Earliest ties win.", 19, GRAY)]
    for i in range(5):
        g.append(text(372+152*i, 122, f"Round {i+1}", 17, GRAY, 600, "middle"))
    for j, row in enumerate(tests):
        task, metric = row["task"], row["metric"]
        y = 143+j*86
        scores = vals[task, "candidate"]
        best = winners[task, "candidate"]
        lo, hi = min(scores.values()), max(scores.values())
        g += [rect(34, y-8, 1012, 1), text(34, y+26, task, 19, INK, 700),
              text(34, y+53, {"accuracy": "Accuracy (%) ↑", "mae": "MAE ↓",
                   "allocation_mae": "MAE ↓", "edit_similarity": "Edit similarity ↑"}[metric], 17, GRAY)]
        points = []
        for i in range(1, 6):
            v = scores[i]
            rise = (v-lo)/(hi-lo or 1)
            if "mae" in metric:
                rise = 1-rise
            points.append((372+(i-1)*152, round(y+36-27*rise, 2)))
        coords = " ".join(f"{x},{yy}" for x, yy in points)
        g.append(f'<polyline points="{coords}" fill="none" stroke="#859DB6" stroke-width="2.5"/>')
        for i, (x, yy) in enumerate(points, 1):
            selected = i == best
            c = AQUA if selected else GRAY
            value = scores[i]
            label = {"accuracy": f"{100*value:.2f}", "mae": f"{value:,.0f}",
                     "allocation_mae": f"{value:.3f}", "edit_similarity": f"{value:.4f}"}[metric]
            g += [f'<circle cx="{x}" cy="{yy}" r="{8 if selected else 5}" fill="{c}"/>',
                  text(x, y+65, label + (" *" if selected else ""), 18, c, 700 if selected else 400, "middle")]
    g.append(text(34, 589, "* Selected on validation. Held-out scores are reported separately.", 17, AQUA, 600))
    save("validation.svg", g)


if __name__ == "__main__":
    cohort()
    trajectories()
