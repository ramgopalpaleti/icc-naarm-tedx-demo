"""Original line illustrations for the Explore TED cards.

Drawn in code from brand colours only, so no third-party artwork or TED
imagery is copied. Each returns an <svg> string (viewBox 320x200).
"""
R, K, W, G, L = "#E62B1E", "#111111", "#FFFFFF", "#3A3A3A", "#1A1A1A"


def _svg(body: str, title: str) -> str:
    return (f'<svg viewBox="0 0 320 200" xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-label="{title}" preserveAspectRatio="xMidYMid slice">'
            f'<rect width="320" height="200" fill="{K}"/>{body}</svg>')


def talks() -> str:  # a stage, a spotlight, one speaker on the red circle
    return _svg(
        f'<polygon points="160,0 110,150 210,150" fill="{W}" opacity=".07"/>'
        f'<ellipse cx="160" cy="152" rx="70" ry="16" fill="{R}"/>'
        f'<circle cx="160" cy="104" r="10" fill="{W}"/>'
        f'<rect x="151" y="116" width="18" height="34" rx="8" fill="{W}"/>'
        f'<rect x="0" y="168" width="320" height="32" fill="{L}"/>'
        f'<circle cx="70" cy="190" r="9" fill="{G}"/><circle cx="110" cy="188" r="9" fill="{G}"/>'
        f'<circle cx="210" cy="188" r="9" fill="{G}"/><circle cx="250" cy="190" r="9" fill="{G}"/>',
        "Speaker on a stage")


def ted_ed() -> str:  # an open book with a light bulb idea
    return _svg(
        f'<path d="M70 150 Q115 130 160 150 L160 70 Q115 50 70 70 Z" fill="none" stroke="{W}" stroke-width="3"/>'
        f'<path d="M250 150 Q205 130 160 150 L160 70 Q205 50 250 70 Z" fill="none" stroke="{W}" stroke-width="3"/>'
        f'<circle cx="160" cy="38" r="16" fill="{R}"/>'
        f'<rect x="153" y="54" width="14" height="8" fill="{W}"/>'
        f'<line x1="160" y1="8" x2="160" y2="16" stroke="{R}" stroke-width="3"/>'
        f'<line x1="132" y1="20" x2="138" y2="26" stroke="{R}" stroke-width="3"/>'
        f'<line x1="188" y1="20" x2="182" y2="26" stroke="{R}" stroke-width="3"/>'
        f'<line x1="90" y1="90" x2="140" y2="96" stroke="{G}" stroke-width="3"/>'
        f'<line x1="90" y1="108" x2="140" y2="114" stroke="{G}" stroke-width="3"/>'
        f'<line x1="180" y1="96" x2="230" y2="90" stroke="{G}" stroke-width="3"/>'
        f'<line x1="180" y1="114" x2="230" y2="108" stroke="{G}" stroke-width="3"/>',
        "Open book and a light bulb")


def podcasts() -> str:  # microphone with sound waves
    arcs = "".join(
        f'<path d="M{160 - r} 100 A{r} {r} 0 0 1 {160 + r} 100" fill="none" stroke="{R if i == 0 else G}" '
        f'stroke-width="3" opacity="{1 - i * .2}"/>' for i, r in enumerate((52, 72, 92, 112))
    )
    return _svg(
        arcs + f'<rect x="146" y="56" width="28" height="56" rx="14" fill="{W}"/>'
        f'<path d="M136 100 Q136 128 160 128 Q184 128 184 100" fill="none" stroke="{W}" stroke-width="3"/>'
        f'<line x1="160" y1="128" x2="160" y2="150" stroke="{W}" stroke-width="3"/>'
        f'<line x1="142" y1="150" x2="178" y2="150" stroke="{W}" stroke-width="3"/>',
        "Microphone and sound waves")


def newsletters() -> str:  # envelope with a red letter
    return _svg(
        f'<rect x="96" y="44" width="128" height="90" fill="{R}" transform="rotate(-6 160 89)"/>'
        f'<line x1="112" y1="66" x2="196" y2="58" stroke="{W}" stroke-width="3"/>'
        f'<line x1="112" y1="80" x2="180" y2="73" stroke="{W}" stroke-width="3"/>'
        f'<rect x="80" y="86" width="160" height="80" fill="{L}" stroke="{W}" stroke-width="3"/>'
        f'<polyline points="80,86 160,136 240,86" fill="none" stroke="{W}" stroke-width="3"/>',
        "Envelope with a letter")


def fellows() -> str:  # a network of connected people
    pts = [(70, 70), (130, 50), (200, 64), (250, 110), (180, 140), (100, 140), (160, 98)]
    lines = "".join(f'<line x1="{pts[6][0]}" y1="{pts[6][1]}" x2="{x}" y2="{y}" stroke="{G}" stroke-width="2"/>'
                    for x, y in pts[:6])
    ring = "".join(f'<line x1="{pts[i][0]}" y1="{pts[i][1]}" x2="{pts[(i + 1) % 6][0]}" y2="{pts[(i + 1) % 6][1]}" '
                   f'stroke="{G}" stroke-width="1.5" opacity=".6"/>' for i in range(6))
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{W}"/>' for x, y in pts[:6])
    return _svg(lines + ring + dots + f'<circle cx="160" cy="98" r="16" fill="{R}"/>', "Network of fellows")


def translators() -> str:  # two speech bubbles, two scripts
    return _svg(
        f'<rect x="58" y="44" width="110" height="74" rx="10" fill="{W}"/>'
        f'<polygon points="80,118 96,118 76,138" fill="{W}"/>'
        f'<text x="113" y="96" font-family="Inter,Arial,sans-serif" font-size="40" font-weight="800" '
        f'text-anchor="middle" fill="{K}">Aa</text>'
        f'<rect x="152" y="86" width="110" height="74" rx="10" fill="{R}"/>'
        f'<polygon points="240,160 224,160 244,180" fill="{R}"/>'
        f'<text x="207" y="138" font-family="Noto Sans Devanagari,Mangal,sans-serif" font-size="40" '
        f'font-weight="700" text-anchor="middle" fill="{W}">अ</text>',
        "Speech bubbles in two languages")


def community() -> str:  # people gathered in a circle
    import math
    people = ""
    for i in range(9):
        a = i / 9 * 2 * math.pi - math.pi / 2
        x, y = 160 + 78 * math.cos(a), 104 + 62 * math.sin(a)
        c = R if i == 0 else W
        people += f'<circle cx="{x:.0f}" cy="{y - 8:.0f}" r="9" fill="{c}"/>' \
                  f'<rect x="{x - 9:.0f}" y="{y + 3:.0f}" width="18" height="16" rx="7" fill="{c}"/>'
    return _svg(f'<circle cx="160" cy="104" r="34" fill="none" stroke="{G}" stroke-width="3"/>' + people,
                "People gathered in a circle")


def tedx_events() -> str:  # map with an "x" pin
    grid = "".join(f'<line x1="{x}" y1="0" x2="{x - 40}" y2="200" stroke="{L}" stroke-width="2"/>' for x in range(40, 400, 48))
    return _svg(
        grid + f'<path d="M30 150 Q110 110 170 140 T300 120" fill="none" stroke="{G}" stroke-width="4"/>'
        f'<path d="M160 40 C130 40 116 62 116 82 C116 112 160 156 160 156 C160 156 204 112 204 82 '
        f'C204 62 190 40 160 40 Z" fill="{R}"/>'
        f'<line x1="148" y1="70" x2="172" y2="94" stroke="{W}" stroke-width="6" stroke-linecap="round"/>'
        f'<line x1="172" y1="70" x2="148" y2="94" stroke="{W}" stroke-width="6" stroke-linecap="round"/>',
        "Map pin marked with an x")


BY_TITLE = {
    "TED Talks": talks, "TED-Ed": ted_ed, "TED Podcasts": podcasts, "TED Newsletters": newsletters,
    "TED Fellows": fellows, "TED Translators": translators, "TED Community": community, "TEDx Events": tedx_events,
}
