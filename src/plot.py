"""Generate the README figure from aggregate results, using only the standard library."""
from pathlib import Path
import csv
from html import escape

folder = Path(__file__).resolve().parents[1] / 'results'
teal, orange, ink, muted = '#006e62', '#b14a24', '#142e43', '#465f70'
parts = []


def rect(x, y, w, h, color, r=0):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')


def text(x, y, label, size=17, color=ink, weight=400, align='start'):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                 f'font-weight="{weight}" text-anchor="{align}">{escape(label)}</text>')


def dot(x, y, color, r=7):
    parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')


def header(category, title, subtitle):
    parts.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 478" width="960" height="478" '
                 'font-family="Arial, sans-serif" role="img"><title>' + escape(title) + '</title>')
    rect(0, 0, 960, 478, '#f5f8f8', 14)
    rect(34, 30, 16, 5, teal)
    text(61, 38, category, 15, teal, 700)
    text(34, 82, title, 30, ink, 700)
    text(35, 115, subtitle, 18, muted)


def save(caption, name="figure.svg"):
    rect(34, 414, 892, 1, '#c9d6d8')
    text(35, 452, caption, 16, muted)
    (folder / name).write_text('\n'.join(parts + ['</svg>']), encoding='utf8')


with (folder / 'scores.csv').open() as f:
    rows = list(csv.DictReader(f))
header('PUBLIC DATA    /    UCI CONGRESSIONAL VOTING RECORDS', 'How much does a voting history help?',
       'Each row predicts the same 6,558 votes. Accuracy and Brier loss give each member equal weight.')
for x, label in [(35, 'OTHER VOTES'), (745, 'ACCURACY'), (920, 'BRIER LOSS')]:
    text(x, 162, label, 14, muted, 700, 'start' if x == 35 else 'end')
for i, row in enumerate(rows):
    y = 200 + 51 * i
    color = teal if i else '#617889'
    text(35, y + 6, ['None', '2 votes', '4 votes', '8 votes'][i], 19, ink, 700)
    rect(183, y - 10, 434, 20, '#e1e9ec', 4)
    rect(183, y - 10, 434 * float(row['accuracy']), 20, color, 4)
    text(745, y + 7, f"{float(row['accuracy']):.1%}", 21, color, 700, 'end')
    text(920, y + 7, f"{float(row['brier']):.3f}", 20, ink, 400, 'end')
text(183, 393, '0%', 15, muted)
text(617, 393, '100%', 15, muted, align='end')
save('431 eligible members    /    5 member-held-out folds    /    Higher accuracy and lower Brier loss are better')

def load_csv(name):
    with (folder / name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def line(x1, y1, x2, y2, color, width=2):
    parts.append(f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{width}"/>')

parts.clear()
header('PUBLIC DATA    /    5 MODELS', 'Accuracy alone misses probability errors',
       'Same targets and reference folds. The issue rate uses no personal history.')
for x, s in [(35,'MODEL'), (510,'ACCURACY'), (919,'BRIER LOSS')]:
    text(x, 160, s, 14, muted, 700, 'start' if x == 35 else 'end')
for i, row in enumerate(load_csv('models.csv')):
    y = 195 + i*45
    acc, loss = float(row['accuracy']), float(row['brier'])
    text(35,y+6,row['model'],18,ink,700)
    rect(192, y-8, 238, 16, '#e1e9ec', 3)
    rect(192, y-8, 238*acc, 16, teal, 3)
    text(510, y+6, f'{acc:.2%}', 18, teal, 700, 'end')
    rect(576, y-8, 254, 16, '#e1e9ec', 3)
    rect(576, y-8, 254*loss/.25, 16, orange, 3)
    text(919, y+6, f'{loss:.4f}', 18, orange, 700, 'end')
save('Accuracy: 0 to 100% (higher is better)     /     Brier loss: 0 to 0.25 (lower is better)', 'models.svg')

parts.clear()
header('PUBLIC DATA    /    RELIABILITY', 'How often does a predicted yes become a yes?',
       'Horizontal: mean predicted probability. Vertical: observed fraction. Each dot represents one bin.')
for i, model in enumerate(['Similarity', 'Naive Bayes', 'Extra Trees']):
    x0 = 85 + i*301
    text(x0+100, 154, model, 18, ink, 700, 'middle')
    for tick in [0, .5, 1]:
        x, y = x0+200*tick, 368-200*tick
        line(x,168,x,368,'#ccd9df',1)
        line(x0,y,x0+200,y,'#ccd9df',1)
        text(x,390,f'{tick:.0%}',14,muted,align='middle')
        text(x0-10,y+5,f'{tick:.0%}',14,muted,align='end')
    line(x0,368,x0+200,168,muted)
    for row in load_csv('calibration.csv'):
        if row['model'] == model:
            dot(x0+200*float(row['predicted']),368-200*float(row['observed']),
                orange if i==1 else teal, 5.5)
save('Diagonal: perfect calibration    /    Ten equal-width bins    /    Pooled votes, 8 observed positions', 'calibration.svg')

parts.clear()
header('PUBLIC DATA    /    16 ISSUES', 'Where does history help most?',
       'Change in accuracy from the issue rate to the similarity model, in percentage points.')
data = load_csv('issues.csv')
baseline = {r['issue']: float(r['accuracy']) for r in data if r['model']=='Issue rate'}
for r in data:
    if r['model'] != 'Similarity':
        continue
    i = int(r['issue'])-1
    delta = (float(r['accuracy'])-baseline[r['issue']])*100
    x = 66+55*i
    color = teal if delta >= 10 else orange
    rect(x-16,351-delta*4.25,32,max(1,delta*4.25),color,3)
    text(x,338-delta*4.25,f'{delta:.1f}',15,color,700,'middle')
    text(x,382,str(i+1),17,ink,align='middle')
line(36,352,921,352,'#bccbd2',1)
save('Issue numbers follow the UCI column order. Rust marks gains below ten percentage points.', 'issues.svg')
