"""The questions, first actions and destinations for The PolyLabs Experiments."""

from html import escape
from typing import NamedTuple

from series_illustrations import illustration

SUBJECTS = {
    "evidence": "Evidence & AI",
    "geometry": "Geometry",
    "numbers": "Numbers",
    "life": "Life & patterns",
    "physics": "Physics",
}


class Activity(NamedTuple):
    key: str
    topic: str
    study: str
    target: str
    question: str
    action: str


# Stable numbers are used in the printable materials. Append new questions.
ACTIVITIES = (
    Activity("gauges", "evidence", "Golden Spectrum Experiment Design", "experiment-design",
             "Would you trust five gauges over two?",
             "Five gauges point left. Two point right. Pulse A1 twice, then change the fault limit. Would you spend your last three credits on one more test?"),
    Activity("line", "geometry", "Emergent Mathematics", "emergent-mathematics#experiment",
             "Can you recover a missing line?",
             "One point and one line have vanished. Count how often each point appears, then try Rebuild."),
    Activity("waves", "numbers", "Golden Spectrum", "golden-spectrum#beats",
             "When do two waves cancel?",
             "Move the marker to the middle zero crossing. Compare the observation counts for the primes 29 and 521."),
    Activity("glider", "life", "LatticeLife", "lattice#surfaces",
             "Will the glider come home?",
             "At generation 200, switch from a torus to a Klein bottle. Now follow the glider for another 200 steps."),
    Activity("stamps", "evidence", "Geometric AI", "geometric-ai#experiment",
             "Which stamps made the T?",
             "Switch from Stamps to Depth. Flip a clue and see how much the odds change."),
    Activity("solid", "geometry", "Geometry Atlas", "geometry-atlas#experiment",
             "Can a shape draw itself?",
             "Turn the two solids together. Move the slider to see how the slowest vibration changes their edges."),
    Activity("cell", "life", "Protocell", "protocell#experiment",
             "Can you steer a swimming cell?",
             "Choose Movement. Change which cilia beat and adjust their angles to make the simulated cell turn."),
    Activity("parity", "life", "Parity rules", "parity#sim",
             "When will one cell repeat?",
             "Start with one live cell. Change the grid size by one, then step through the pattern and compare periods."),
    Activity("cube", "geometry", "Geometric computation", "geometric-computation#stopping",
             "Which corner settles the question?",
             "Two models agree on four corners of a cube. Choose an unseen corner that forces them to give different answers."),
    Activity("turn", "physics", "Quantum Geometry", "quantum-geometry#repeatable-tests",
             "Can a measurement change the outcome?",
             "Skip the middle test, then update the bits for repeatability. Compare the two turns in this classical model."),
    Activity("walk", "numbers", "Prime geometry", "prime-geometry#walk",
             "Can five primes find their way back?",
             "Step through two turns of exchanges. Add another 2 to the sum and see which moves become possible."),
    Activity("digits", "numbers", "Digit maps", "digit-maps#explore",
             "What changes when you change base?",
             "Open Digit maps. Change the base and explore the loops made by repeatedly adding up squared digits."),
    Activity("quote", "evidence", "Corpus Lens", "corpus-lens#gate-title",
             "Is that quote really on the page?",
             "Compare an exact quote with one stitched from two passages. Try your own wording against the fictional page."),
    Activity("bank", "evidence", "Corpus Lens · Investigations", "investigations#filters",
             "What did the search filter hide?",
             "Remove the name from a search for invoice K-204. Trace the payment through four fictional documents."),
    Activity("checks", "physics", "Quantum codes", "codes#checks",
             "Which qubits does a check touch?",
             "Switch from an X check to a Z check. Follow the highlighted qubits across the two grids in the model."),
    Activity("atlas", "numbers", "The linear atlas", "atlas#eigen",
             "Why do some patterns repeat sooner?",
             "Pick a rule and change the grid size. Colour the map by order to see which entries set the period."),
)


# Each comparison is a distinct interactive view of existing measurements.
COMPARISONS = (
    Activity("noise", "evidence", "Research Loop", "research-loop#lab-go",
             "When should a machine run another test?", "Change the noise level and compare the strategies."),
    Activity("sky", "physics", "Microwave background", "microwave-background#rings",
             "How much sky makes a ring?", "Change the visible fraction and count candidates in simulated skies."),
    Activity("valve", "life", "Protocell", "protocell-chapter-3#valve",
             "Does a swimmer benefit from a dimmer switch?", "Change the training world and compare fitness."),
    Activity("titles", "evidence", "Plato’s Key", "platos-key#aliases",
             "Can a model name the article?", "Change the number of titles and compare first guesses."),
    Activity("paths", "numbers", "Grid paths", "grid-paths#tail-sweep",
             "Does a longer tail help the best path?", "Change the skew of the distribution and inspect the lower tail."),
    Activity("reads", "geometry", "Geometric computation", "geometric-computation#read-cost",
             "When do fewer reads cost more?", "Change the price of looking up one value."),
    Activity("families", "numbers", "Golden families", "golden-families#density",
             "What changes when you cube a label?", "Select a power of 59 and compare observed prime counts with the proposed limit."),
    Activity("scale", "life", "Scale-up", "scale-up#su-rung-title",
             "Can a small grid predict a larger one?", "Switch between three measures and inspect a rung of the comparison."),
    Activity("laws", "life", "Settling times", "settling#st-title",
             "Which law fits the settling times?", "Isolate the logarithmic fit and inspect the spread of the runs."),
    Activity("distance", "physics", "Code census", "census#d-title",
             "How does code distance grow?", "Compare every value of k with the best at each size."),
)


FOLLOW_UPS = {
    "line": [("Hide a clue", "clues"), ("Find the dimension", "dimension"), ("Build addition", "addition")],
    "stamps": [("Train the networks", "view-compare"), ("Hide switches", "view-learner")],
    "solid": [("Compare twin shapes", "view-twins")],
    "cell": [("Steer the cell", "view-motion"), ("Inspect weights", "view-matrix")],
    "cube": [("Join cycles", "cycles"), ("Test memory", "memory")],
    "turn": [("Cube probabilities", "cube-probabilities"), ("The Bell limit", "bell-limit")],
    "checks": [("Count logical qubits", "count")],
}


def local_link(target, *, clean=False):
    page, separator, anchor = target.partition("#")
    return escape(page + ("" if clean else ".html") + separator + anchor)


def item_list(origin):
    return {
        "@type": "ItemList",
        "numberOfItems": len(ACTIVITIES),
        "itemListElement": [
            {"@type": "ListItem", "position": n, "name": item.question,
             "url": f"{origin}/{local_link(item.target, clean=True)}"}
            for n, item in enumerate(ACTIVITIES, 1)
        ],
    }


def tile(item, number=None):
    featured = number == 1
    art = illustration(item.key) if number else ""
    index = f'<span class="series-no">{number:02d}</span>' if number else ""
    extras = ""
    if featured:
        extras = """
        <div class="series-resources">
          <a href="assets/experiments/seven-gauges.pdf">Print the puzzle</a>
          <a href="assets/experiment-design/when-can-we-stop-measuring.pdf">Research note</a>
          <a href="https://polylabs-research-golden-spectrum-experiment-design.static.hf.space/">Full demo ↗</a>
        </div>"""
    elif item.key in FOLLOW_UPS:
        page = item.target.partition("#")[0]
        links = " ".join(
            f'<a href="{local_link(page + "#" + fragment)}">{escape(name)}</a>'
            for name, fragment in FOLLOW_UPS[item.key]
        )
        extras = f'<div class="series-resources">{links}</div>'
    classes = "run-tile" if number else "study-link"
    if featured:
        classes += " opener"
    return f"""<article class="{classes}" id="try-{item.key}" data-subject="{item.topic}">
      {art}<div class="series-copy">
        <div class="series-meta">{index}{escape(item.study)}</div>
        <h3><a href="{local_link(item.target)}">{escape(item.question)}</a></h3>
        <p>{escape(item.action)}</p>
        <span class="series-go" aria-hidden="true">{"Try the experiment " if featured else ""}→</span>{extras}
      </div>
    </article>"""


def render(source):
    topics = [
        f'<button type="button" data-filter="{key}" aria-pressed="false">{escape(name)}</button>'
        for key, name in SUBJECTS.items()
    ]
    blocks = {
        "run-count": str(len(ACTIVITIES)),
        "comparison-count": str(len(COMPARISONS)),
        "subjects": "\n        ".join(topics),
        "experiments": "\n    ".join(tile(item, i) for i, item in enumerate(ACTIVITIES, 1)),
        "comparisons": "\n    ".join(tile(item) for item in COMPARISONS),
    }
    for label, content in blocks.items():
        placeholder = f"<!--{label}-->"
        if source.count(placeholder) != 1:
            raise ValueError(f"Missing or duplicate collection block {label}")
        source = source.replace(placeholder, content)
    return source
