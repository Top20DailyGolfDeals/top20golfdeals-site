"""DJ's mascot (the layers in tools/viral/mascot, made by cut_mascot.py) as movable parts. (0,0) is the ground between his feet.

Put art() once inside the page's <defs>; every other function returns SVG that refers to it.
"""
import base64, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mascot as m                                 # only for the driver he holds

K, X0, Y0 = .62, 650, 1200                         # picture pixels to video pixels; the picture point that sits at (0,0)
JOINT_L, JOINT_R = (346, 512), (948, 568)          # where the arms meet the ball, in picture pixels
_at = lambda p: (round((p[0] - X0) * K), round((p[1] - Y0) * K))
SHOULDER_L, SHOULDER_R = _at(JOINT_L), _at(JOINT_R)
L_DOWN = -138                                      # turns the waving arm down to his side
OUT = 'stroke="#0b0b0b" stroke-linecap="round" stroke-linejoin="round"'


def art():
    out = ""
    for n in ("legs", "arm_l", "arm_r", "body", "body_blank"):
        out += f'<image id="dj-{n}" width="1264" height="1264" href="data:image/png;base64,{base64.b64encode((HERE / "mascot" / (n + ".png")).read_bytes()).decode()}"/>'
    return out + '<clipPath id="dj-e1"><ellipse cx="583" cy="378" rx="54" ry="68" transform="rotate(5 583 378)"/></clipPath><clipPath id="dj-e2"><ellipse cx="703" cy="398" rx="54" ry="68" transform="rotate(5 703 398)"/></clipPath>'


_pic = lambda n, x=X0, y=Y0: f'<g transform="scale({K}) translate({-x},{-y})"><use href="#dj-{n}"/></g>'
legs = lambda: _pic("legs")


def body(mood="happy"):
    """Ball, cap and face. "flat" is his unimpressed face: DJ's eyes half closed, level brows, straight mouth."""
    if mood == "happy":
        return _pic("body")
    lids = ''.join(f'<g clip-path="url(#dj-e{i})"><rect x="{x - 70}" y="{y - 80}" width="140" height="76" fill="#fbd21c"/><path d="M{x - 70},{y - 6} L{x + 70},{y + 2}" {OUT} stroke-width="10"/></g>'
                   f'<ellipse cx="{x}" cy="{y}" rx="51" ry="65" transform="rotate(5 {x} {y})" fill="none" {OUT} stroke-width="7"/>' for i, x, y in ((1, 583, 378), (2, 703, 398)))
    return (f'<g transform="scale({K}) translate({-X0},{-Y0})"><use href="#dj-body_blank"/>{lids}<g fill="none" {OUT}><path d="M528,290 L622,296 M684,312 L776,322" stroke-width="13"/>'
            '<path d="M538,560 C590,536 660,540 722,572" stroke-width="13"/><path d="M528,546 L546,572 M730,558 L716,584" stroke-width="9"/></g></g>')


def left_arm():
    """Waving arm, shoulder at (0,0), drawn raised as in DJ's picture. Draw it behind the ball."""
    return _limb(-8, -6, 20, 10) + _pic("arm_l", *JOINT_L)


def _limb(x0, y0, x1, y1):                         # fills the gap at the joint once the arm turns
    return f'<path d="M{x0},{y0} L{x1},{y1}" {OUT} stroke-width="33"/><path d="M{x0},{y0} L{x1},{y1}" stroke="#f9bd05" stroke-width="23" stroke-linecap="round"/>'


def right_arm(item=None):
    """Gloved arm hanging from (0,0). With no item he leans on his driver."""
    arm = _limb(-14, -8, 0, 0) + _pic("arm_r", *JOINT_R)
    if item is None:
        return m.driver(100, 150, 8, 208) + arm
    return f'<g transform="rotate(18)"><g transform="translate(92,152) rotate(-34)">{item}</g>{arm}</g>'
