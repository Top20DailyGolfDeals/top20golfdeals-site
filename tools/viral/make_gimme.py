"""Skit: the friend who says "that's good" on every putt, never more than 10 feet out (DJ's limit), then Hi-Vis posts the score. Usage: python3 tools/viral/make_gimme.py OUT_DIR [POST_DATE]"""
import pathlib, re, sys
import kit
bh, rig, INK, np = kit.bh, kit.rig, kit.INK, kit.np
DUR = 18.4
CUT = [0, 3.2, 5.6, 8.0, 10.6, 15.8]
POST = 1.7                                         # seconds into the last scene when he taps Post Score
inner = lambda s: re.sub(r"^<svg[^>]*>|</svg>$", "", s)


def flag(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse rx="44" ry="14" fill="#1c2a1c"/><path d="M0,0 L0,-420" stroke="#121212" stroke-width="16"/><path d="M0,0 L0,-420" stroke="#fff" stroke-width="8"/>'
            f'<path d="M4,-416 L150,-366 L4,-312Z" fill="#e2452f" {INK}/></g>')


ball = lambda x, y, r=24: f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" {INK}/>'


def bubble(i, x, y, s, tail):
    return (f'<g id="u{i}" opacity="0"><g transform="translate({x},{y}) scale({s})"><path d="M-250,-90 H250 Q290,-90 290,-50 V50 Q290,90 250,90 H{tail + 60} L{tail + 40},160 L{tail - 10},90 H-250 Q-290,90 -290,50 V-50 Q-290,-90 -250,-90Z" fill="#fff" {INK}/>'
            '<text text-anchor="middle" y="28" font-family="A" font-weight="900" font-size="84" fill="#121212">That\'s good!</text></g></g>')


def man(i, x, y, s):
    r = rig.SHOULDER_R
    return (f'<g id="m{i}" data-x="{x}" data-y="{y}" data-s="{s}">{rig.legs()}<g transform="translate({r[0]},{r[1]})">{rig.right_arm()}</g><g id="l{i}">{rig.left_arm()}</g>'
            f'{rig.body("happy")}</g>')


def putt(i, bx, by, hx, hy, s):
    """One green: ball, hole and the dotted line between them. The hole gets farther up the green as the putt gets longer."""
    k = lambda f: (bx + (hx - bx) * f, by + (hy - by) * f)
    (x1, y1), (x2, y2) = k(.2), k(.86)
    return (flag(hx, hy, s) + f'<path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}" stroke="#fff" stroke-width="9" stroke-dasharray="4 24" stroke-linecap="round"/>'
            + ball(bx, by) + man(i, 330, 1700, .86) + bubble(i, 720, 800, .9, 180))


def phone():
    """A made-up score posting screen, laid out the way handicap apps do it: no real app's name, logo or artwork."""
    t = lambda x, y, size, txt, fill="#14284b", anchor="middle", w=800: f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="A" font-weight="{w}" font-size="{size}" fill="{fill}">{txt}</text>'
    row = lambda y, a, b: f'<path d="M34,{y + 26} H506" stroke="#d5dbe3" stroke-width="3"/>' + t(38, y, 34, a, "#4a5870", "start", 600) + t(502, y, 36, b, anchor="end")
    return (f'<rect x="-22" y="-22" width="584" height="1044" rx="74" fill="#17191c" {INK}/><rect width="540" height="1000" rx="54" fill="#f4f6f9"/><path d="M0,150 V54 Q0,0 54,0 H486 Q540,0 540,54 V150Z" fill="#14284b"/>'
            '<rect x="200" y="16" width="140" height="26" rx="13" fill="#17191c"/>' + t(270, 112, 46, "Round Summary", "#fff")
            + t(270, 208, 34, "Hi-Vis", w=800) + t(270, 250, 28, "18 Holes, White Tees", "#4a5870", w=600)
            + t(270, 448, 220, "71", w=900) + t(270, 502, 32, "Adjusted Gross Score", "#4a5870", w=600)
            + row(572, "Front 9", "35") + row(636, "Back 9", "36") + row(700, "Fairways Hit", "9 / 14")
            + '<g id="pp"><rect x="16" y="746" width="508" height="92" rx="20" fill="#ffd84a" stroke="#121212" stroke-width="6"/>' + t(270, 806, 41, "Putts per Round = 18", "#121212", w=900) + '</g>'
            + '<g id="btn"><rect x="78" y="868" width="432" height="92" rx="46" fill="#c8202f"/>' + t(294, 930, 44, "Post Score", "#fff") + '</g>'
            + '<g id="done"><rect x="78" y="868" width="432" height="92" rx="46" fill="#1b7a4a"/><path d="M116,914 l18,20 l34,-40" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>' + t(328, 930, 42, "Score Posted", "#fff") + '</g>')


def holding():
    """His gloved hand on the edge of the phone. Coordinates are video pixels."""
    d = "M424,1452 Q470,1474 506,1402"
    return (f'<path d="{d}" fill="none" {INK} stroke-width="28"/><path d="{d}" fill="none" stroke="#f9bd05" stroke-width="18" stroke-linecap="round"/>'
            f'<g transform="translate(508,1372) scale(1.15)"><path d="M-34,-34 C-34,-52 30,-52 44,-40 C52,-28 44,-20 46,-12 C54,-4 46,6 46,12 C52,22 44,30 40,34 C30,46 -22,46 -32,32 C-40,14 -40,-14 -34,-34Z" fill="#fff" {INK} stroke-width="7"/>'
            f'<path d="M2,-18 H45 M0,4 H46 M2,25 H42" fill="none" {INK} stroke-width="5"/></g>')


def build(out, post=None):
    rig.dress(post)
    sky, green = inner(bh.sky_svg()), re.sub(r'<ellipse[^>]*fill="(#1c2a1c|#000)"[^>]*/>', "", inner(bh.fairway_svg()))   # each scene places its own hole
    bg = f'<g>{sky}<g transform="translate(-60,0)">{inner(bh.hills_svg())}</g><g transform="translate(-120,0)">{inner(bh.trees_svg())}</g>{green}</g>'
    scenes = [
        bg + putt(0, 700, 1700, 850, 1690, 1.0),
        bg + putt(1, 650, 1700, 900, 1610, .84),
        bg + putt(2, 640, 1700, 930, 1490, .66),
        bg + putt(3, 630, 1700, 955, 1380, .52),
        '<rect width="1080" height="1920" fill="#1b7a4a"/>' + man(4, 270, 1760, .8).replace(rig.right_arm(), "") + f'<g id="card"><g transform="translate(500,440)">{phone()}</g>{holding()}</g>']
    caps = ["Golfing with the friend who says \"that's good\"", "5 feet", "8 feet", "10 feet", "Posts it anyway."]
    html = '<svg class="full" viewBox="0 0 1080 1920" width="1080" height="1920"><defs>' + rig.art() + '</defs>' + "".join(f'<g id="s{i}"><g id="z{i}">{s}</g></g>' for i, s in enumerate(scenes)) + '</svg>'
    html += "".join(f'<div class="cap ink" id="c{i}"{" style=font-size:84px" if i == 0 else ""}>{c}</div>' for i, c in enumerate(caps))
    html += '<div class="cap ink" id="d0" style="top:530px;font-size:84px;color:#ffd84a">2 feet</div>'
    html += (f'<div id="end"><img src="{kit.LOGO()}" style="width:380px;margin-top:420px"><div style="font:900 96px/1.04 A;margin-top:50px">We can\'t fix<br>your score.</div><div style="font:900 96px/1.04 A;margin-top:26px;color:#ffd84a">We can fix<br>what you pay.</div>'
             '<div style="display:inline-block;margin-top:46px;background:#db5538;border-radius:22px;padding:20px 36px;font:800 52px A">Golf deals: Link in Bio</div><div style="font:600 38px A;margin-top:26px">top20dailygolfdeals.com</div></div>')
    css = ".cap{position:absolute;left:60px;right:60px;top:240px;text-align:center;font:900 110px/1.04 A;opacity:0}#end{position:absolute;inset:0;background:#0f3b2a;text-align:center;opacity:0}"
    js = f"""const C={CUT};function draw(t){{let k=0;while(k<5&&t>=C[k+1])k++;const u=t-C[k];
 for(let i=0;i<5;i++){{op('s'+i,i==k?1:0);$('c'+i).style.opacity=0;if(i!=k)continue;const c=$('c'+i);c.style.opacity=1;c.style.transform=`scale(${{i?.6+.4*back(u/.22):1}})`;
  const zz=1+.015*u;tf('z'+i,`translate(540,960) scale(${{i==4?1:zz}}) translate(-540,-960)`);
  const m=$('m'+i),bt=i==0?1.5:.85,cheer=i==4?cl((u-{POST}-.1)/.2):cl((u-bt-.15)/.2),hop=cheer*Math.abs(Math.sin((u-bt)*9))*34;
  m.setAttribute('transform',`translate(${{m.dataset.x}},${{m.dataset.y-(i==4?0:hop)}}) scale(${{m.dataset.s}})`);
  tf('l'+i,`translate({rig.SHOULDER_L[0]},{rig.SHOULDER_L[1]}) rotate(${{{rig.L_DOWN}*(1-cheer)+cheer*14*Math.sin(u*16)}})`);
  if(i<4){{op('u'+i,u>bt?1:0);const s=.5+.5*back((u-bt)/.22);tf('u'+i,`translate(760,800) scale(${{s}}) translate(-760,-800)`)}}
  else{{const s=back(u/.3),p=u-{POST},press=Math.max(0,1-Math.abs(p)/.14);tf('card',`translate(0,${{(1-s)*900}})`);tf('m4',`translate(270,${{1760+(1-s)*900}}) scale(.8)`);
   tf('btn',`translate(270,914) scale(${{1-.12*press}}) translate(-270,-914)`);op('btn',p<0?1:0);op('done',p<0?0:1);tf('done',`translate(270,914) scale(${{.8+.2*back(p/.25)}}) translate(-270,-914)`);
   const q=p-.7;op('pp',q>0?1:0);tf('pp',`translate(270,792) scale(${{q<.35?.5+.55*back(q/.3):1.05+.025*Math.sin(q*9)}}) translate(-270,-792)`)}}}}
 $('d0').style.opacity=k==0?1:0;$('end').style.opacity=k==5?1:0;$('end').style.transform=`scale(${{.92+.08*back(u/.3)}})`}}"""
    out.mkdir(parents=True, exist_ok=True); (out / "page.html").write_text(kit.shell(css, html, js))
    s = kit.Synth(DUR); s.groove(0, CUT[4], .2, (48, 45, 41, 43)); s.groove(CUT[4], CUT[5], .16, (48, 48))
    for i in range(4):
        t = CUT[i] + (1.5 if i == 0 else .85); g = 1
        for j, m in enumerate((72, 79)): s.bell(m, t + j * .1, .4 * g)
        if i: s.put(s.noise(.22, 600, 6000) * np.sin(np.pi * s.x(.22) / .22), CUT[i] - .12, .3)
    x = s.x(.05); s.put(np.sin(2 * np.pi * 1400 * x) * np.exp(-x / .012), CUT[4] + POST, .5)     # the tap
    for j, m in enumerate((72, 76, 79, 84, 88)): s.bell(m, CUT[4] + POST + .1 + j * .06, .3, 1.0)
    for j, m in enumerate((72, 76, 79, 84)): s.bell(m, CUT[5] + j * .09, .28, 1.4)
    s.save(out / "audio.wav"); print(DUR)


if __name__ == "__main__":
    build(pathlib.Path(sys.argv[1]), *sys.argv[2:3])
