#!/usr/bin/env python3
"""Draws the header of my GitHub profile.

Every square is a real day from my contribution graph. The squares fly off to spell
my name, Uyu the cat sits down on top, and then everything goes home again. Today's
square becomes one of the cat's eyes. It is a plain SVG animated with CSS, no JavaScript.

    python3 redraw.py              ask GitHub for the last year (needs GITHUB_TOKEN)
    python3 redraw.py days.json    use a saved response instead

.github/workflows/redraw.yml runs this every night.
"""
import json
import os
import random
import sys
import urllib.request
from string import Template

LOGIN = "doyeonjeong"
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date weekday contributionLevel } }
      }
    }
  }
}"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

# Only the letters I need. 7 squares wide, 11 tall.
FONT = {
    "D": "11111.. 1111111 11..111 11...11 11...11 11...11 11...11 11...11 11..111 1111111 11111..",
    "O": ".11111. 1111111 11...11 11...11 11...11 11...11 11...11 11...11 11...11 1111111 .11111.",
    "Y": "11...11 11...11 11...11 111.111 .11111. ..111.. ..111.. ..111.. ..111.. ..111.. ..111..",
    "E": "1111111 1111111 11..... 11..... 111111. 111111. 11..... 11..... 11..... 1111111 1111111",
    "N": "11...11 111..11 111..11 1111.11 1111.11 11.1111 11.1111 11..111 11..111 11...11 11...11",
}

# Uyu. "#" is white fur, s stripes, n nose, E eyes, and 1 to d the tail from base to tip.
# My name and the rest of the cat need 360 squares. The tail takes whatever is left, and
# the graph is a little longer every day until a new week starts, so the tail is too.
CAT = """
.s.....s.dcb
.ss...ss...a
.s##s##s..89
.sE###E#..7.
.###n###..65
.########..4
##s####s##23
##########1.
""".split()
TAIL = "123456789abcd"

THEMES = {
    "dark": {
        "text": "#f0f6fc",
        "month": "#9198a1",
        "today": "#e3b341",
        "glint": "#dafbe1",
        "levels": ["#151b23", "#033a16", "#196c2e", "#2ea043", "#56d364"],
        "name": ["#7ee787", "#56d364", "#2ea043", "#238636"],
        "cat": {"#": "#f0f6fc", "s": "#8b949e", "n": "#ff9492", "E": "#e3b341"},
    },
    "light": {
        "text": "#1f2328",
        "month": "#59636e",
        "today": "#bf8700",
        "glint": "#aceebb",
        "levels": ["#eff2f5", "#aceebb", "#4ac26b", "#2da44e", "#116329"],
        "name": ["#4ac26b", "#2da44e", "#1a7f37", "#116329"],
        "cat": {"#": "#d1d9e0", "s": "#6e7781", "n": "#ff8182", "E": "#bf8700"},
    },
}

WIDTH, HEIGHT = 880, 372
STEP, SIZE = 16, 13  # distance between squares, and the side of one
GRAPH_TOP, NAME_TOP = 142, 168

# .x moves a square sideways, .y moves it up or down and spins it. Two curves make an arc.
CSS = Template("""
text { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif }
.x, .y, .cap { animation-duration: 13s; animation-iteration-count: infinite; animation-delay: var(--d, 0s); animation-fill-mode: both }
.x { animation-name: x; animation-timing-function: cubic-bezier(.45, 0, .15, 1) }
.y { animation-name: y; animation-timing-function: cubic-bezier(.3, -.55, .25, 1.12); transform-box: fill-box; transform-origin: center }
.cap { animation-name: cap }
@keyframes x {
  0%, 13% { transform: translateX(0) }
  25%, 84% { transform: translateX(var(--x)) }
  95%, 100% { transform: translateX(0) }
}
@keyframes y {
  0%, 13% { transform: translateY(0) rotate(0); fill: var(--a) }
  25%, 84% { transform: translateY(var(--y)) rotate(var(--r)); fill: var(--b) }
  95%, 100% { transform: translateY(0) rotate(0); fill: var(--a) }
}
@keyframes cap { 0%, 13% { opacity: 1 } 16%, 94% { opacity: 0 } 98%, 100% { opacity: 1 } }

.letter { stroke: $glint; stroke-width: 3; stroke-opacity: 0; animation-name: y, glint; animation-delay: var(--d, 0s), var(--g, 0s) }
.eye { animation-name: y, blink; animation-delay: var(--d), 0s }
.now { animation-name: y, now; animation-delay: var(--d), 0s }
.tail { animation-name: y, wag; animation-delay: var(--d), 0s }
@keyframes glint { 0%, 40% { stroke-opacity: 0 } 42.5% { stroke-opacity: .85 } 46%, 100% { stroke-opacity: 0 } }
@keyframes blink { 0%, 37%, 39%, 41%, 43%, 66%, 68%, 100% { scale: 1 1 } 38%, 42%, 67% { scale: 1 .12 } }
@keyframes now {
  0%, 4%, 8%, 12% { scale: 1 1 }
  2%, 6%, 10% { scale: 1.45 1.45 }
  37%, 39%, 41%, 43%, 66%, 68%, 100% { scale: 1 1 }
  38%, 42%, 67% { scale: 1 .12 }
}
@keyframes wag {
  0%, 48%, 52.01%, 56%, 60.01%, 64%, 70.01%, 74%, 78.01%, 100% { translate: 0 0 }
  48.01%, 52%, 56.01%, 60%, 64.01%, 70%, 74.01%, 78% { translate: 16px 0 }
}
@media (prefers-reduced-motion: reduce) {
  .x, .y, .cap { animation: none }
  .x { transform: translateX(var(--x)) }
  .y { transform: translateY(var(--y)); fill: var(--b) }
  .cap { opacity: 0 }
}
""")


def fetch():
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def read(answer):
    """Total for the year, and one (column, row, level, date) per day, oldest first."""
    if answer.get("errors"):
        sys.exit(f"GitHub said: {answer['errors']}")
    calendar = answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [
        (column, day["weekday"], LEVELS.index(day["contributionLevel"]), day["date"])
        for column, week in enumerate(calendar["weeks"])
        for day in week["contributionDays"]
    ]
    return calendar["totalContributions"], sorted(days)


def name_squares(name="DOYEON"):
    return sorted(
        (8 * i + column, row)
        for i, letter in enumerate(name)
        for row, line in enumerate(FONT[letter].split())
        for column, dot in enumerate(line)
        if dot == "1"
    )


def cat_squares(tail):
    return [
        (column, row, kind)
        for row, line in enumerate(CAT)
        for column, kind in enumerate(line)
        if kind not in "." + TAIL[tail:]
    ]


def spread(count, total):
    """`count` positions spaced evenly over range(total)."""
    return {int((i + 0.5) * total / count) for i in range(count)}


def draw(total, days, theme, phone):
    colors = THEMES[theme]
    columns = days[-1][0] + 1
    letters = name_squares()
    name_width = (letters[-1][0] + 1) * STEP
    graph_left = (WIDTH - columns * STEP + 3) / 2
    name_left = (WIDTH - name_width + 3) / 2
    cat_left = name_left + 33 * STEP  # from the last O across to the N
    cat_top = NAME_TOP - len(CAT) * STEP

    tail = len(days) - len(letters) - len(cat_squares(0))
    if not 0 < tail <= len(TAIL):
        sys.exit(f"I don't know how to draw {len(days)} days")
    cat = cat_squares(tail)
    eye = next(part for part in cat if part[2] == "E")
    cat.remove(eye)

    # Days for the cat are picked evenly, so it is made of the whole year.
    *past, today = days
    picked = spread(len(cat), len(past))
    cat_days = [day for i, day in enumerate(past) if i in picked]
    letter_days = [day for i, day in enumerate(past) if i not in picked]

    squares = []

    def fly(day, x, y, fill, delay, look="", glint=0):
        x0, y0 = graph_left + day[0] * STEP, GRAPH_TOP + day[1] * STEP
        start = colors["today"] if day is today else colors["levels"][day[2]]
        spin = random.choice((-180, -90, 90, 180))
        shine = f";--g:{glint:.2f}s" if glint else ""
        squares.append(
            f'<g class="x" style="--x:{x - x0:.0f}px;--d:{delay:.2f}s">'
            f'<rect class="y {look}" x="{x0:.0f}" y="{y0:.0f}" width="{SIZE}" height="{SIZE}" rx="3"'
            f' style="--y:{y - y0:.0f}px;--a:{start};--b:{fill};--r:{spin}deg{shine}"/></g>'
        )

    for day, (column, row) in zip(letter_days, letters):
        shade = int((row + random.uniform(-0.9, 0.9)) / 2.8)  # lighter at the top, a little uneven
        fill = colors["name"][min(3, max(0, shade))]
        delay = 0.012 * column + random.uniform(0, 0.28)
        fly(day, name_left + column * STEP, NAME_TOP + row * STEP, fill, delay, "letter", 0.02 * (column + row))

    for day, (column, row, kind) in zip(cat_days, sorted(cat, key=lambda part: part[0])):
        look = "eye" if kind == "E" else "tail" if kind in TAIL[4:] else ""  # the base stays still
        fill = colors["cat"]["s" if kind in TAIL else kind]
        delay = 1.0 + 0.05 * (len(CAT) - row) + random.uniform(0, 0.12)
        fly(day, cat_left + column * STEP, cat_top + row * STEP, fill, delay, look)
    fly(today, cat_left + eye[0] * STEP, cat_top + eye[1] * STEP, colors["cat"]["E"], 1.55, "now")

    # The caption GitHub puts above the graph. Month names are too small to read on a phone.
    size, lift = (34, 34) if phone else (20, 44)
    caption = (
        f'<text x="{graph_left:.0f}" y="{GRAPH_TOP - lift}" font-size="{size}" fill="{colors["text"]}">'
        f"{total:,} contributions in the last year</text>"
    )
    if not phone:
        starts = []
        for column, row, _, date in days:
            if row == 0 and (not starts or starts[-1][1] != date[5:7]):
                starts.append((column, date[5:7]))
        for i, (column, month) in enumerate(starts):
            if i + 1 == len(starts) or starts[i + 1][0] - column > 2:  # skip a month too narrow for its label
                caption += (
                    f'<text x="{graph_left + column * STEP:.0f}" y="{GRAPH_TOP - 10}" font-size="12"'
                    f' fill="{colors["month"]}">{MONTHS[int(month) - 1]}</text>'
                )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img"'
        ' aria-label="A year of contributions rearranges itself into the name Doyeon, with a cat sitting on top">'
        f'<style>{CSS.substitute(glint=colors["glint"])}</style>'
        f'<g class="cap">{caption}</g>{"".join(squares)}</svg>'
    )


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as file:
            answer = json.load(file)
    else:
        answer = fetch()
    total, days = read(answer)
    random.seed(7)  # the same graph always gives the same picture
    pictures = {
        f"hero-{theme}{'-m' if phone else ''}.svg": draw(total, days, theme, phone)
        for theme in THEMES
        for phone in (False, True)
    }
    os.makedirs(ASSETS, exist_ok=True)
    for name, svg in pictures.items():
        with open(os.path.join(ASSETS, name), "w") as file:
            file.write(svg)
    print(f"{total:,} contributions over {len(days)} days")


if __name__ == "__main__":
    main()
