"""flower.py - generates Bloom's breathing flower as an SVG string.

Big picture: ONE generator plus a PRESET for each breathing technique.

    preset (petals, color)
        -> petals_to_k          (how many petals -> rose-curve number k)
        -> rose_points          (list of (x, y) points tracing the petals)
        -> points_to_path       (SVG path string "M x,y L x,y ... Z")
        -> build_flower_svg     (full <svg> text, ready for the browser)
"""
import math

# ---------------------------------------------------------------------------
# Constants (yours to tune)
# ---------------------------------------------------------------------------
DEFAULT_RADIUS = 80   # petal length in SVG units; the viewBox below spans -100..100
DEFAULT_STEPS = 360   # how many points we sample around the full circle
VIEWBOX = "-100 -100 200 200"   # puts (0, 0) in the middle of the picture

# ---------------------------------------------------------------------------
# Presets: one entry per breathing technique.
# "petals" is how many petals the flower has, "color" is a hex color.
# (Yours to change: colors and petal counts are a starting draft.
#  Note: not every petal count is possible with a rose curve; see petals_to_k.)
# ---------------------------------------------------------------------------
PRESETS = {
    "box":              {"label": "Box breathing",      "petals": 4,  "color": "#7f9bb5"},
    "four_seven_eight": {"label": "4-7-8 breathing",    "petals": 5,  "color": "#9b8bd4"},
    "extended_exhale":  {"label": "Extended exhale",    "petals": 8,  "color": "#8fbf9f"},
    "coherent":         {"label": "Coherent breathing", "petals": 12, "color": "#6fb8b3"},
    "even":             {"label": "Even breathing",     "petals": 7,  "color": "#e6c35c"},
}


def get_preset(technique):
    """Return the preset dictionary for a technique name, or raise ValueError."""
    if technique not in PRESETS:
        raise ValueError(f"Unknown technique: {technique!r}. Choose from {list(PRESETS)}")
    return PRESETS[technique]


# ---------------------------------------------------------------------------
# STEP 1: petals -> k
# ---------------------------------------------------------------------------
def petals_to_k(petals):
        # the formula used is r = radius · |cos(kθ)| --> that is why k=3 doesn't work
        if type(petals)!= int or petals<3:
            raise ValueError(f'invalid number of petals! {petals}')
        if petals%2 == 1:
            k = petals
        elif petals%4 ==0:
            k = petals//2
        else:
            raise ValueError(f'invalid number of petals! {petals}')
        return k
                    
    




# ---------------------------------------------------------------------------
# STEP 2: the rose curve
# ---------------------------------------------------------------------------
def rose_points(k, radius=DEFAULT_RADIUS, steps=DEFAULT_STEPS):
    """Return a list of (x, y) points tracing the rose curve r = radius * cos(k * theta).

    For each i from 0 up to `steps`:
        theta = 2 * pi * i / steps          # the angle
        r     = radius * cos(k * theta)     # distance from the center
        x     = r * cos(theta)              # polar -> x
        y     = r * sin(theta)              # polar -> y
    Hint: r can be negative; that is normal, it draws petals on the far side.
    """
    if k<=0 or type(k)!=int or radius<=0 or steps<=0:
        raise ValueError
    points = []
    for i in range(0,steps+1):
        theta = 2 * math.pi * i / steps
        r = radius * math.cos(k * theta)
        x  = r * math.cos(theta)
        y  = r * math.sin(theta)
        points.append((x,y))
    return points



# ---------------------------------------------------------------------------
# STEP 3: points -> SVG path
# ---------------------------------------------------------------------------
def points_to_path(points):
    if len(points)<2:                       # fewer than 2 points
        raise ValueError('there should be 2 points at least')     # include a helpful message

    parts = []
    for p in points:            # unpack each point into x and y
        parts.append(f"{p[0]:.2f},{p[1]:.2f}")         # your Step 2 f-string

    return "M " +" L ".join(parts) + " Z"                    # "M " + joined parts + " Z"

# ---------------------------------------------------------------------------
# STEP 4: assemble the full flower
# ---------------------------------------------------------------------------
def build_flower_svg(technique, radius=DEFAULT_RADIUS, steps=DEFAULT_STEPS):
    preset = get_preset(technique)                  # step 1: get the preset for this technique
    color = preset["color"]                   # pull the color out of the preset
    k = petals_to_k(preset["petals"])                       # step 2: petals -> k (use the preset's petals)
    points = rose_points(k, radius, steps)                  # step 3: the rose points
    path = points_to_path(points)                    # step 4: the path string

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VIEWBOX}" width="300">
    <path d="{path}" fill="{color}" fill-opacity="0.6" stroke="{color}"/>
    <circle r="8" fill="white"/>
    </svg>"""
    return svg

# ---------------------------------------------------------------------------
# STEP 5 (Day 2): animation timings
# ---------------------------------------------------------------------------
def breathing_animation(inhale, hold_in, exhale, hold_out, breaths):
    """Return an <animateTransform> tag that scales the flower with the breath.

    The flower should be small at the start, grow during the inhale, stay big
    during hold_in, shrink during the exhale, and stay small during hold_out.
    SVG needs the times as FRACTIONS of one full cycle, e.g. for 4-4-4-4 (16 s):
        keyTimes = "0; 0.25; 0.5; 0.75; 1"
        values   = "0.4; 1; 1; 0.4; 0.4"     (the scale at each of those times)

    TODO (Day 2): compute total = inhale + hold_in + exhale + hold_out, then the
          keyTimes from the running totals, and return the tag with
          dur=f"{total}s" and repeatCount=breaths.
    TODO (defensive): raise ValueError for negative times, a total of zero,
          or breaths that is not a positive whole number.
    """
    raise NotImplementedError("TODO: write breathing_animation (Day 2)")


if __name__ == "__main__":
    # Quick demo: `python flower.py` writes one .svg file per technique.
    # Open them in a browser to look at your flowers.
    for name in PRESETS:
        filename = f"flower_{name}.svg"
        with open(filename, "w") as f:
            f.write(build_flower_svg(name))
        print("wrote", filename)
