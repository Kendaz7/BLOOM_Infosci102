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
# Size and animation settings for the generated SVG.
# ---------------------------------------------------------------------------
DEFAULT_RADIUS = 80   # petal length in SVG units; the viewBox below spans -100..100
DEFAULT_STEPS = 360   # how many points we sample around the full circle
VIEWBOX = "-100 -100 200 200"   # puts (0, 0) in the middle of the picture
BUD_SCALE = 0.4
EASING = "0.4 0 0.6 1"

# ---------------------------------------------------------------------------
# Presets: one entry per breathing technique.
# "petals" is how many petals the flower has, "color" is a hex color.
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
# Convert a petal count to the rose-curve number k.
# ---------------------------------------------------------------------------
def petals_to_k(petals):
        """Find k for a supported number of petals in the rose curve."""
        # Odd k produces k petals; even k produces twice as many.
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
# Calculate points along the rose curve.
# ---------------------------------------------------------------------------
def rose_points(k, radius=DEFAULT_RADIUS, steps=DEFAULT_STEPS):
    """Return a list of (x, y) points tracing the rose curve r = radius * cos(k * theta).

    For each i from 0 up to `steps`:
        theta = 2 * pi * i / steps          # the angle
        r     = radius * cos(k * theta)     # distance from the center
        x     = r * cos(theta)              # polar -> x
        y     = r * sin(theta)              # polar -> y
    A negative r is normal: it places a point on the opposite side of the center.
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
# Turn the points into an SVG path.
# ---------------------------------------------------------------------------
def points_to_path(points):
    """Connect the points with straight lines and close the SVG path."""
    if len(points)<2:
        raise ValueError('there should be 2 points at least')

    parts = []
    for p in points:
        parts.append(f"{p[0]:.2f},{p[1]:.2f}")

    return "M " +" L ".join(parts) + " Z"  # M moves to the first point; L connects and Z closes.

# ---------------------------------------------------------------------------
# Assemble the complete flower.
# ---------------------------------------------------------------------------
def build_flower_svg(technique, radius=DEFAULT_RADIUS, steps=DEFAULT_STEPS,
                     timings=None, breaths=None):
    """Return the full SVG text for a technique's flower.

    If `timings` (inhale, hold_in, exhale, hold_out) and `breaths` are given, the
    flower is wrapped in a group that breathes. Otherwise it is a still picture.
    """
    preset = get_preset(technique)
    color = preset["color"]
    k = petals_to_k(preset["petals"])
    points = rose_points(k, radius, steps)
    path = points_to_path(points)

    shapes = f"""<path d="{path}" fill="{color}" fill-opacity="0.6" stroke="{color}"/>
    <circle r="8" fill="white"/>"""

    if timings is not None:
        animation = breathing_animation(*timings, breaths)
        # The group starts as a small bud; the animation scales it up and down.
        shapes = f'<g id="flower" transform="scale({BUD_SCALE})">{shapes}{animation}</g>'

    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VIEWBOX}" width="300">{shapes}</svg>'

# ---------------------------------------------------------------------------
# Turn the breathing timings into an SVG animation.
# ---------------------------------------------------------------------------
def breathing_animation(inhale, hold_in, exhale, hold_out, breaths):
    """Return an <animateTransform> tag that scales the flower with the breath.

    One cycle: small -> big during the inhale, stays big during hold_in,
    big -> small during the exhale, stays small during hold_out.
    SVG wants the times as FRACTIONS of one full cycle (keyTimes).
    Holds of 0 seconds are skipped, so keyTimes never repeat a value.
    """
    timings = [inhale, hold_in, exhale, hold_out]
    for value in timings:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise ValueError(f"timings must be numbers of 0 or more, got {value!r}")
    if isinstance(breaths, bool) or not isinstance(breaths, int) or breaths < 1:
        raise ValueError(f"breaths must be a whole number of 1 or more, got {breaths!r}")
    total = sum(timings)
    if total == 0:
        raise ValueError("the timings can't all be zero")

    # (how long the phase lasts, the flower's scale when the phase ends)
    phases = [(inhale, 1.0), (hold_in, 1.0), (exhale, BUD_SCALE), (hold_out, BUD_SCALE)]

    key_times = [0.0]            # the cycle starts at time 0 ...
    scales = [BUD_SCALE]         # ... with the flower closed
    elapsed = 0
    for seconds, scale_after in phases:
        if seconds > 0:
            elapsed += seconds
            key_times.append(elapsed / total)
            scales.append(scale_after)

    key_times_text = "; ".join(f"{t:.4f}" for t in key_times)
    scales_text = "; ".join(str(s) for s in scales)
    splines_text = "; ".join([EASING] * (len(key_times) - 1))   # one curve per segment

    return (
        f'<animateTransform id="breath-anim" attributeName="transform" type="scale" '
        f'values="{scales_text}" keyTimes="{key_times_text}" '
        f'calcMode="spline" keySplines="{splines_text}" '
        f'dur="{total}s" repeatCount="{breaths}" begin="indefinite" fill="freeze"/>'
    )


if __name__ == "__main__":
    # `python flower.py` writes one SVG file per technique for a visual preview.
    for name in PRESETS:
        filename = f"flower_{name}.svg"
        with open(filename, "w") as f:
            f.write(build_flower_svg(name))
        print("wrote", filename)
