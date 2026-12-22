"""The mascot from tools/mascot.py split into movable parts. (0,0) is the ground between his feet."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import mascot as m

GROUND = 750
SHOULDER_L, SHOULDER_R = (-178, m.CY + 10 - GROUND), (180, m.CY + 40 - GROUND)
FACE_Y = m.CY - GROUND
L_DOWN = -146                                     # turns the waving arm down to his side
at = lambda body: f'<g transform="translate({-m.CX},{-GROUND})">{body}</g>'


def legs():
    cx, cy = m.CX, m.CY
    return at(m.limb(cx - 70, cy + 160, cx - 110, 700, -18) + m.limb(cx + 70, cy + 160, cx + 96, 700, 18) + m.shoe(cx - 110, 700, -1) + m.shoe(cx + 96, 700, 1))


def ball():
    return at(f"<defs>{m.FACE_DEFS}</defs>" + m.ball_body())


def face(mood):
    s = m.face(mood)
    return at(s.replace('"ec', f'"{mood}').replace("#ec", f"#{mood}").replace('"mc"', f'"m{mood}"').replace("#mc", f"#m{mood}"))


cap = lambda: at(m.cap())


def left_arm():
    """Waving arm, shoulder at (0,0), drawn raised."""
    return m.limb(0, 0, -78, -130, -40) + m.glove_wave(-78, -130, -18)


def right_arm(item=None):
    """Right arm hanging from (0,0). With no item he leans on his driver."""
    if item is None:
        return m.limb(0, 0, 56, 110, 26) + m.driver(76, 156, 14, 125) + m.glove_fist(56, 110, -30)
    return m.limb(0, 0, 34, 132, 14) + f'<g transform="translate(48,168) rotate(-16)">{item}</g>' + m.glove_fist(34, 124, -14)
