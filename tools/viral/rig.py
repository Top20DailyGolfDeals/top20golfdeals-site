"""DJ's mascot (the layers in tools/viral/mascot, made by cut_mascot.py) as movable parts. (0,0) is the ground between his feet.

Put art() once inside the page's <defs>; every other function returns SVG that refers to it.
"""
import base64, datetime, pathlib, sys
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


SANTA_LAST_DAY = datetime.date(2026, 12, 25)       # DJ: Santa cap through 12/25/2026, then back to the T2GD cap
HAT = "cap"


def dress(post_date=None):
    """Choose his hat for the day the video posts (a date, "YYYY-MM-DD", or None for today). Call it before drawing him."""
    global HAT
    d = datetime.date.fromisoformat(post_date) if isinstance(post_date, str) else post_date or datetime.date.today()
    HAT = "santa" if d <= SANTA_LAST_DAY else "cap"


def santa():
    """Santa cap in picture pixels, drawn over his white cap, with the T2GD badge kept on the front."""
    fur = "M352,262 C336,214 366,190 398,192 C410,160 452,146 484,152 C514,122 566,116 600,130 C636,110 690,116 716,136 C756,126 806,142 826,168 C866,162 904,182 912,208 C948,218 958,258 934,284 C914,308 872,302 856,284 C826,298 784,284 768,262 C736,268 700,252 686,232 C654,242 616,232 600,214 C572,230 532,230 510,218 C492,242 456,250 436,244 C424,280 366,292 352,262Z"
    return (f'<g {OUT} stroke-width="13"><path d="M392,226 C404,92 506,-92 690,-104 C846,-112 972,-26 1006,136 L950,150 C942,128 934,112 922,100 C928,140 930,180 926,232Z" fill="#d8232e"/>'
            '<path d="M922,100 C900,58 866,28 828,12" fill="none" stroke-width="10"/><path d="M470,120 C500,40 560,-30 640,-58" fill="none" stroke="#f0606a" stroke-width="16"/>'
            f'<path d="{fur}" fill="#fff"/><path d="M930,170 C916,140 946,112 972,122 C992,98 1036,108 1040,140 C1068,152 1066,196 1038,202 C1028,230 984,230 974,208 C944,212 922,194 930,170Z" fill="#fff"/>'
            '<path d="M966,186 C978,196 996,196 1006,186 M1000,146 C1012,146 1020,154 1022,166" fill="none" stroke="#c9ced3" stroke-width="8"/>'
            '<path d="M420,214 C440,206 452,198 462,186 M566,178 C584,176 596,168 604,156 M736,206 C756,206 768,198 776,186 M868,248 C884,248 894,240 900,228" fill="none" stroke="#c9ced3" stroke-width="8"/></g>'
            '<clipPath id="dj-badge"><circle cx="661" cy="97" r="62.5"/></clipPath><g transform="translate(-22,-68)"><g clip-path="url(#dj-badge)"><use href="#dj-body_blank"/></g></g>')


_pic = lambda n, x=X0, y=Y0: f'<g transform="scale({K}) translate({-x},{-y})"><use href="#dj-{n}"/></g>'
legs = lambda: _pic("legs")


def body(mood="happy"):
    """Ball, cap and face. "flat" is his unimpressed face: DJ's eyes half closed, level brows, straight mouth."""
    hat = f'<g transform="scale({K}) translate({-X0},{-Y0})">{santa()}</g>' if HAT == "santa" else ""
    if mood == "happy":
        return _pic("body") + hat
    lids = ''.join(f'<g clip-path="url(#dj-e{i})"><rect x="{x - 70}" y="{y - 80}" width="140" height="76" fill="#fbd21c"/><path d="M{x - 70},{y - 6} L{x + 70},{y + 2}" {OUT} stroke-width="10"/></g>'
                   f'<ellipse cx="{x}" cy="{y}" rx="51" ry="65" transform="rotate(5 {x} {y})" fill="none" {OUT} stroke-width="7"/>' for i, x, y in ((1, 583, 378), (2, 703, 398)))
    return (f'<g transform="scale({K}) translate({-X0},{-Y0})"><use href="#dj-body_blank"/>{lids}<g fill="none" {OUT}><path d="M528,290 L622,296 M684,312 L776,322" stroke-width="13"/>'
            '<path d="M538,560 C590,536 660,540 722,572" stroke-width="13"/><path d="M528,546 L546,572 M730,558 L716,584" stroke-width="9"/></g></g>') + hat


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


def swing_parts(length=262):
    """Both arms and a driver for a real two-handed swing. Draw it in front of body(), include SWING_JS, then call swing(q)."""
    limb = lambda i: f'<path id="sw{i}o" fill="none" {OUT} stroke-width="34"/><path id="sw{i}" fill="none" stroke="#f9bd05" stroke-width="23" stroke-linecap="round"/>'
    fist = lambda i, fill, extra="": (f'<g id="sw{i}"><path d="M-30,-22 C-32,-38 26,-40 32,-24 C38,-8 38,16 30,26 C18,36 -20,36 -30,24 C-38,10 -38,-8 -30,-22Z" fill="{fill}" {OUT} stroke-width="7"/>'
                                      f'<path d="M-2,-14 H31 M-4,2 H34 M-2,18 H30" fill="none" {OUT} stroke-width="5"/>{extra}</g>')
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="2" fill="#0b0b0b"/>' for x, y in ((-20, -12), (-12, -4), (-21, 4), (-13, 12)))
    return (f'<g id="swing">{limb("T")}<g id="swC">{m.driver(0, -46, 0, length + 46)}</g>{limb("L")}{fist("Th", "#fbc707")}{fist("Lh", "#fff", dots)}</g>')


# swing(q): q = 0 at address and impact, -1 at the top of the backswing, 1 at the finish. Seen from the front, he is a
# right-handed golfer: DJ gave him a glove on his left hand, which leads and sits at the top of the grip.
SWING_JS = """function swing(q){const M=Math,b=M.max(0,-q),f=M.max(0,q),p=q*(q<0?1.85:2.05),R=q<0?mix(178,235,b):mix(178,262,f),
 gx=12*(1-M.abs(q))+M.sin(p)*R,gy=-404+M.cos(p)*178,th=-q*(q<0?168:150),c=M.cos(th*M.PI/180),s=M.sin(th*M.PI/180),
 hand=d=>[gx-s*d,gy+c*d],set=(i,v)=>$(i).setAttribute('d',v),tr=(i,P)=>tf(i,`translate(${P[0]},${P[1]}) rotate(${th})`),
 L=hand(-20),T=hand(26),sl=[mix(184,118,b),mix(-392,-322,b)],st=[mix(-187,-112,f),mix(-410,-322,f)],
 arm=(i,a,h,k)=>{const d=`M${a[0]},${a[1]} Q${k[0]},${k[1]} ${h[0]},${h[1]}`;set(i,d);set(i+'o',d)};
 tr('swC',[gx,gy]);tr('swLh',L);tr('swTh',T);
 arm('swL',sl,L,[mix(mix(150,-40,b),330,f),mix(mix(-262,-226,b),-372,f)]);arm('swT',st,T,[mix(mix(-150,-335,b),40,f),mix(mix(-262,-352,b),-216,f)])}
"""
