"""Skit: the friend who says "that's good" from farther and farther away. Usage: python3 tools/viral/make_gimme.py OUT_DIR"""
import pathlib, re, sys
import kit
bh, rig, INK, np = kit.bh, kit.rig, kit.INK, kit.np
DUR = 17.0
CUT = [0, 3.2, 5.9, 8.7, 11.8, 14.4]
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
            f'{rig.ball()}{rig.face("excited" if i == 4 else "happy")}{rig.cap()}</g>')


def build(out):
    sky, green = inner(bh.sky_svg()), re.sub(r'<ellipse[^>]*fill="(#1c2a1c|#000)"[^>]*/>', "", inner(bh.fairway_svg()))   # each scene places its own hole
    bg = f'<g>{sky}<g transform="translate(-60,0)">{inner(bh.hills_svg())}</g><g transform="translate(-120,0)">{inner(bh.trees_svg())}</g>{green}</g>'
    lines = "".join(f'<path d="M{x},1240 L{x - 120},1560" stroke="#fff" stroke-width="14"/>' for x in range(160, 1300, 230))
    car = (f'<g transform="translate(760,1330)"><path d="M-260,60 C-260,-10 -200,-20 -150,-24 L-90,-110 H90 L160,-24 C240,-16 270,0 270,60Z" fill="#3f97e8" {INK}/><path d="M-110,-28 L-74,-90 H-6 V-28Z M14,-90 H78 L124,-28 H14Z" fill="#d9f1fb" {INK}/>'
           f'<circle cx="-150" cy="62" r="46" fill="#26282b" {INK}/><circle cx="160" cy="62" r="46" fill="#26282b" {INK}/></g>')
    sign = f'<g transform="translate(160,1220)"><path d="M0,0 V-330" stroke="#121212" stroke-width="20"/><rect x="-90" y="-470" width="180" height="180" rx="22" fill="#1f5fd1" {INK}/><text text-anchor="middle" y="-326" font-family="A" font-weight="900" font-size="150" fill="#fff">P</text></g>'
    scenes = [
        bg + flag(890, 1690, 1.0) + ball(745, 1700) + man(0, 345, 1700, .92) + bubble(0, 700, 800, 1.0, 180),
        bg + flag(930, 1330, .62) + ball(720, 1700) + man(1, 345, 1700, .92) + bubble(1, 720, 800, .86, 180),
        bg + flag(930, 1002, .28) + f'<path d="M-40,1560 C140,1450 700,1450 900,1560 C960,1700 860,1800 420,1800 C60,1800 -60,1700 -40,1560Z" fill="#efe1b5" stroke="#c9b67c" stroke-width="10"/>' + man(2, 330, 1790, .95)
        + '<path d="M-60,1700 C120,1630 620,1630 860,1700 C900,1800 700,1830 420,1830 C100,1830 -80,1800 -60,1700Z" fill="#e6d49f" stroke="#c9b67c" stroke-width="10"/>' + ball(720, 1690) + bubble(2, 740, 820, .66, 150),
        f'{sky}<g transform="translate(-120,170)">{inner(bh.trees_svg())}</g><rect y="1130" width="1080" height="790" fill="#6b7278"/><rect y="1118" width="1080" height="26" fill="#d5d9da" {INK}/>{lines}{car}{sign}' + man(3, 345, 1700, .92) + ball(720, 1700) + bubble(3, 880, 820, .42, 150),
        f'<rect width="1080" height="1920" fill="#1b7a4a"/><g id="card"><rect x="150" y="560" width="780" height="620" rx="30" fill="#fffdf2" {INK}/><text x="540" y="680" text-anchor="middle" font-family="A" font-weight="800" font-size="70" fill="#1b3a27">Today\'s score</text>'
        '<path d="M210,720 H870" stroke="#1b3a27" stroke-width="6"/><text x="540" y="1060" text-anchor="middle" font-family="A" font-weight="900" font-size="360" fill="#c8372d">71</text></g>' + man(4, 540, 1860, .95)]
    caps = ["Golfing with the friend who says \"that's good\"", "12 feet", "In the bunker", "The parking lot", "Career best."]
    html = '<svg class="full" viewBox="0 0 1080 1920" width="1080" height="1920">' + "".join(f'<g id="s{i}"><g id="z{i}">{s}</g></g>' for i, s in enumerate(scenes)) + '</svg>'
    html += "".join(f'<div class="cap ink" id="c{i}"{" style=font-size:84px" if i == 0 else ""}>{c}</div>' for i, c in enumerate(caps))
    html += '<div class="cap ink" id="d0" style="top:530px;font-size:84px;color:#ffd84a">2 feet</div>'
    html += (f'<div id="end"><img src="{kit.LOGO()}" style="width:380px;margin-top:420px"><div style="font:900 96px/1.04 A;margin-top:50px">We can\'t fix<br>your score.</div><div style="font:900 96px/1.04 A;margin-top:26px;color:#ffd84a">We can fix<br>what you pay.</div>'
             '<div style="display:inline-block;margin-top:46px;background:#db5538;border-radius:22px;padding:20px 36px;font:800 52px A">Golf deals: Link in Bio</div><div style="font:600 38px A;margin-top:26px">top20dailygolfdeals.com</div></div>')
    css = ".cap{position:absolute;left:60px;right:60px;top:240px;text-align:center;font:900 110px/1.04 A;opacity:0}#end{position:absolute;inset:0;background:#0f3b2a;text-align:center;opacity:0}"
    js = f"""const C={CUT};function draw(t){{let k=0;while(k<5&&t>=C[k+1])k++;const u=t-C[k];
 for(let i=0;i<5;i++){{op('s'+i,i==k?1:0);$('c'+i).style.opacity=0;if(i!=k)continue;const c=$('c'+i);c.style.opacity=1;c.style.transform=`scale(${{i?.6+.4*back(u/.22):1}})`;
  const zz=1+.015*u;tf('z'+i,`translate(540,960) scale(${{i==4?1:zz}}) translate(-540,-960)`);
  const m=$('m'+i),bt=i==0?1.5:.85,cheer=i==4?1:cl((u-bt-.15)/.2),hop=cheer*Math.abs(Math.sin((u-bt)*9))*34;
  m.setAttribute('transform',`translate(${{m.dataset.x}},${{m.dataset.y-(i==2?0:hop)}}) scale(${{m.dataset.s}})`);
  tf('l'+i,`translate({rig.SHOULDER_L[0]},{rig.SHOULDER_L[1]}) rotate(${{{rig.L_DOWN}*(1-cheer)+cheer*14*Math.sin(u*16)}})`);
  if(i<4){{op('u'+i,u>bt?1:0);const s=.5+.5*back((u-bt)/.22);tf('u'+i,`translate(760,800) scale(${{s}}) translate(-760,-800)`)}}
  else{{const s=back(u/.3);tf('card',`translate(540,870) rotate(${{-4*s}}) scale(${{.5+.5*s}}) translate(-540,-870)`)}}}}
 $('d0').style.opacity=k==0?1:0;$('end').style.opacity=k==5?1:0;$('end').style.transform=`scale(${{.92+.08*back(u/.3)}})`}}"""
    out.mkdir(parents=True, exist_ok=True); (out / "page.html").write_text(kit.shell(css, html, js))
    s = kit.Synth(DUR); s.groove(0, CUT[3], .2, (48, 45, 41, 43)); s.groove(CUT[4], CUT[5], .16, (48, 48))
    for i in range(4):
        t = CUT[i] + (1.5 if i == 0 else .85); g = (1, .8, .55, .3)[i]
        for j, m in enumerate((72, 79)): s.bell(m, t + j * .1, .4 * g)
        if i: s.put(s.noise(.22, 600, 6000) * np.sin(np.pi * s.x(.22) / .22), CUT[i] - .12, .3)
    x = s.x(CUT[4] - CUT[3]); s.put(s.noise(CUT[4] - CUT[3], 200, 900) * .3, CUT[3], .15)       # quiet parking lot
    x = s.x(.3); s.put(np.sign(np.sin(2 * np.pi * 420 * x)) * .4 + np.sign(np.sin(2 * np.pi * 530 * x)) * .4, CUT[3] + 1.9, .1)  # distant horn
    for j, m in enumerate((72, 76, 79, 84, 88)): s.bell(m, CUT[4] + j * .06, .3, 1.0)
    for j, m in enumerate((72, 76, 79, 84)): s.bell(m, CUT[5] + j * .09, .28, 1.4)
    s.save(out / "audio.wav"); print(DUR)


if __name__ == "__main__":
    build(pathlib.Path(sys.argv[1]))
