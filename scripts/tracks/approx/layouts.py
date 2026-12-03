"""
Approximate layouts of the circuits librecorsa.org hosts, drawn from memory as corner sequences: our own geometry, not
a copy of anyone's model. Each is 'S<m>' (a straight) and 'A<deg>/<radius>' (an arc, left positive), written for an
anticlockwise lap. The engine below normalises the turning to a closed loop, closes the gap by adjusting the
straights, scales it to the real lap length and mirrors it for a clockwise circuit.
"""
import math
import numpy as np

# id: (name, layout, country, city, lengthM, turns, direction, altitudeM, relief m, street, spec, reverse)
C = {}
def add(i, name, layout, country, city, length, turns, dirn, alt, relief, street, spec, reverse=False):
    C[i] = dict(id=i, name=name, layout=layout, country=country, city=city, lengthM=length, turns=turns,
                direction=dirn, alt=alt, relief=relief, street=street, spec=spec, reverse=reverse)

add('chang', 'Chang International Circuit', 'Grand Prix layout', 'Thailand', 'Buriram', 4569.28, 10, 'clockwise', 165, 6, False,
    'S650 A95/45 S180 A-80/55 S120 A150/30 S350 A-70/50 S300 A100/55 S250 A90/40 S200 A-50/80 S180 A110/50 S160 A45/60')
add('okayama', 'Okayama International Circuit', 'Grand Prix layout', 'Japan', 'Mimasaka, Okayama', 3710.41, 12, 'clockwise', 260, 20, False,
    'S520 A90/35 S120 A-60/40 S100 A110/25 S200 A-50/60 S160 A80/45 S150 A-90/30 S140 A100/40 S180 A60/55 S130 A-40/70 S110 A90/35')
add('okayama_piper', 'Okayama International Circuit', 'Piper course', 'Japan', 'Mimasaka, Okayama', 1966.13, 7, 'clockwise', 260, 10, False,
    'S320 A100/30 S100 A-70/35 S120 A120/25 S150 A90/35 S100 A-50/40 S140 A60/40 S90')
add('okayama_drift', 'Okayama International Circuit', 'Formula Drift layout', 'Japan', 'Mimasaka, Okayama', 1965.44, 7, 'clockwise', 260, 10, False,
    'S300 A110/28 S80 A-80/30 S100 A130/22 S130 A80/32 S90 A-60/35 S120 A70/38 S100')
add('spielberg', 'Red Bull Ring', 'Grand Prix layout', 'Austria', 'Spielberg', 4314.25, 8, 'clockwise', 680, 24, False,
    'S720 A95/30 S520 A100/55 S240 A-20/200 S300 A110/60 S260 A-40/120 S400 A50/80 S200 A80/60 S350')
add('spielberg_south', 'Red Bull Ring', 'South course', 'Austria', 'Spielberg', 2335.8, 6, 'clockwise', 680, 14, False,
    'S500 A100/45 S300 A90/50 S180 A-30/90 S260 A110/45 S220 A60/70 S100')
add('spielberg_inner', 'Red Bull Ring', 'Inner skill course', 'Austria', 'Spielberg', 931.91, 13, 'clockwise', 680, 3, False,
    'S120 A90/14 S40 A-90/14 S40 A90/14 S40 A-90/14 S50 A120/16 S30 A-60/14 S30 A80/14 S50 A-70/14 S40 A100/14 S40 A-80/16 S30 A90/14 S60 A70/16 S60')
add('monaco', 'Circuit de Monaco', 'Grand Prix layout', 'Monaco', 'Monte Carlo', 3309.26, 17, 'clockwise', 20, 36, True,
    'S350 A90/25 S120 A-40/35 S100 A60/20 S90 A-100/18 S80 A130/12 S60 A-80/15 S180 A80/30 S150 A-60/30 S110 A90/25 S140 A-50/50 S200 A100/40 S90 A-90/20 S80 A90/18 S160 A70/60 S260')
add('dunsfold', 'Dunsfold Aerodrome', 'Full lap', 'United Kingdom', 'Dunsfold', 2879.85, 9, 'anticlockwise', 45, 3, False,
    'S650 A60/80 S200 A-40/100 S350 A90/60 S300 A100/70 S250 A-50/80 S200 A70/60 S300 A90/70 S250')
add('istanbul_park', 'Istanbul Park', 'Grand Prix layout', 'Turkey', 'Istanbul', 5318.57, 14, 'anticlockwise', 130, 40, False,
    'S700 A100/40 S120 A-80/50 S180 A60/80 S220 A110/50 S200 A-60/90 S260 A150/60 S300 A-90/120 S250 A90/80 S180 A-70/100 S200 A100/60 S350 A60/70 S150')
add('oschersleben', 'Motorsport Arena Oschersleben', 'Grand Prix layout', 'Germany', 'Oschersleben', 3686.26, 14, 'clockwise', 90, 4, False,
    'S450 A90/35 S120 A-70/40 S110 A100/30 S150 A-50/45 S100 A90/30 S200 A-100/35 S150 A110/30 S100 A-60/40 S160 A80/35 S140 A-50/60 S120 A70/40 S200')
add('grobnik', 'Automotodrom Grobnik', 'Full circuit', 'Croatia', 'Grobnik', 4166.78, 15, 'anticlockwise', 290, 28, False,
    'S600 A80/50 S150 A-60/60 S140 A120/35 S160 A-80/45 S120 A90/40 S200 A60/80 S180 A-70/60 S140 A100/40 S160 A-50/70 S150 A80/50 S200 A-40/90 S180 A70/60 S300')
add('barbagallo', 'Barbagallo Raceway', 'Long circuit', 'Australia', 'Wellard, Perth', 2393.72, 7, 'clockwise', 20, 3, False,
    'S600 A90/35 S250 A-90/40 S200 A90/35 S350 A90/40 S300 A90/35 S150')
add('vir', 'Virginia International Raceway', 'Full course', 'United States', 'Alton, Virginia', 5251.48, 17, 'clockwise', 120, 30, False,
    'S600 A60/80 S250 A-90/45 S160 A100/40 S220 A-60/70 S140 A90/55 S280 A-70/60 S150 A110/45 S200 A-50/90 S300 A80/70 S180 A-90/50 S160 A90/45 S250 A60/100 S200')
add('le_mans_82', 'Circuit de la Sarthe 1982', 'Full circuit', 'France', 'Le Mans', 13646.33, 17, 'clockwise', 50, 14, False,
    'S2500 A90/60 S3200 A30/150 S600 A70/80 S900 A-50/100 S700 A150/50 S600 A-80/80 S500 A60/90 S800 A90/60 S700 A60/150 S900')
add('sachsenring', 'Sachsenring', 'Grand Prix layout', 'Germany', 'Hohenstein-Ernstthal', 3655.88, 11, 'anticlockwise', 330, 45, False,
    'S350 A100/30 S150 A-80/35 S120 A90/30 S200 A-60/40 S150 A120/25 S140 A-90/40 S160 A70/45 S120 A-50/50 S200 A100/35 S250')
add('sachsenring_short', 'Sachsenring', 'Short course', 'Germany', 'Hohenstein-Ernstthal', 1520.29, 3, 'anticlockwise', 330, 12, False,
    'S350 A120/40 S200 A100/60 S250 A140/40 S300')
add('norisring', 'Norisring', 'Street circuit', 'Germany', 'Nuremberg', 2157.33, 6, 'anticlockwise', 310, 1, True,
    'S650 A100/20 S60 A80/20 S600 A-30/40 S100 A110/18 S70 A70/20 S100')
add('vir_north', 'Virginia International Raceway', 'North course', 'United States', 'Alton, Virginia', 3659.61, 17, 'clockwise', 120, 22, False,
    'S330 A60/60 S120 A-80/40 S110 A100/35 S150 A-60/50 S110 A90/35 S140 A-70/45 S100 A100/30 S130 A-50/60 S120 A80/40 S160')
add('vir_south', 'Virginia International Raceway', 'South course', 'United States', 'Alton, Virginia', 2610.3, 8, 'clockwise', 120, 14, False,
    'S400 A90/45 S200 A-70/50 S180 A110/40 S250 A90/50 S200 A-40/80 S240 A80/45 S200')
add('vir_grand_east', 'Virginia International Raceway', 'Grand East course', 'United States', 'Alton, Virginia', 6456.36, 26, 'clockwise', 120, 30, False,
    'S600 A60/70 S200 A-90/40 S120 A90/35 S180 A-60/50 S130 A80/40 S250 A-80/45 S140 A100/35 S200 A-50/70 S160 A90/40 S120 A-70/45 S160 A110/35 S180 A-60/60 S150 A90/45 S250 A-40/90 S220 A70/50 S200 A-80/50 S140 A90/40 S200 A60/80 S300')
add('vir_grand_west', 'Virginia International Raceway', 'Grand West course', 'United States', 'Alton, Virginia', 6635.02, 28, 'clockwise', 120, 30, False,
    'S560 A70/70 S180 A-80/40 S130 A100/35 S170 A-70/50 S140 A90/40 S240 A-60/45 S150 A90/35 S200 A-60/70 S170 A100/40 S130 A-80/45 S170 A90/35 S190 A-50/60 S160 A80/45 S240 A-50/90 S230 A60/50 S190 A-70/50 S150 A100/40 S210 A70/80 S280')
add('vir_patriot', 'Virginia International Raceway', 'Patriot course', 'United States', 'Alton, Virginia', 1571.08, 13, 'anticlockwise', 120, 5, False,
    'S150 A90/18 S50 A-90/18 S40 A100/16 S70 A-80/20 S40 A110/16 S50 A-70/18 S60 A90/18 S40 A-80/16 S50 A100/18 S60 A60/25 S80')
add('vir_patriot_reverse', 'Virginia International Raceway', 'Patriot course reversed', 'United States', 'Alton, Virginia', 1571.38, 13, 'clockwise', 120, 5, False,
    'S150 A90/18 S50 A-90/18 S40 A100/16 S70 A-80/20 S40 A110/16 S50 A-70/18 S60 A90/18 S40 A-80/16 S50 A100/18 S60 A60/25 S80', True)
add('bridgehampton', 'Bridgehampton Race Circuit', 'Full circuit', 'United States', 'Bridgehampton, New York', 4540.22, 11, 'clockwise', 15, 10, False,
    'S500 A90/40 S250 A-50/70 S200 A100/45 S300 A-70/60 S200 A90/40 S350 A60/80 S250 A-60/60 S200 A80/50 S300')
add('speedvegas', 'SpeedVegas', 'Full circuit', 'United States', 'Pahrump, Nevada', 1844.41, 10, 'anticlockwise', 800, 6, False,
    'S250 A90/20 S60 A-90/22 S70 A90/20 S80 A-70/25 S60 A110/18 S70 A-80/20 S80 A90/20 S60 A-60/25 S90 A100/22 S100')
add('riverside', 'Riverside International Raceway', 'Long course', 'United States', 'Riverside, California', 5233.68, 10, 'clockwise', 460, 14, False,
    'S900 A60/150 S400 A-30/200 S350 A120/50 S300 A90/80 S450 A-40/150 S350 A100/60 S300 A90/90 S400')
add('riverside_short', 'Riverside International Raceway', 'Short course', 'United States', 'Riverside, California', 4034.92, 10, 'clockwise', 460, 14, False,
    'S700 A60/120 S300 A-30/150 S280 A120/45 S240 A90/70 S350 A-40/120 S280 A100/50 S240 A90/80 S300')
add('riverside_nascar', 'Riverside International Raceway', 'NASCAR course', 'United States', 'Riverside, California', 4153.22, 9, 'clockwise', 460, 14, False,
    'S760 A60/130 S320 A-30/160 S300 A110/50 S250 A100/75 S380 A-40/130 S300 A100/55 S250 A90/85 S320')
add('watkins_glen', 'Watkins Glen International', 'Grand Prix course', 'United States', 'Watkins Glen, New York', 5464.23, 14, 'clockwise', 300, 22, False,
    'S600 A100/45 S300 A-60/150 S250 A90/60 S400 A-70/100 S300 A100/50 S250 A-60/80 S200 A90/50 S300 A50/200 S350 A-40/100 S250 A100/50 S200')
add('watkins_glen_short', 'Watkins Glen International', 'Short course', 'United States', 'Watkins Glen, New York', 3931.54, 9, 'clockwise', 300, 18, False,
    'S500 A100/45 S260 A-60/150 S220 A90/60 S330 A-70/100 S260 A100/50 S220 A-60/80 S180 A90/50 S300')
add('willow_springs', 'Willow Springs International Raceway', 'Big Willow', 'United States', 'Rosamond, California', 3940.17, 9, 'clockwise', 790, 16, False,
    'S800 A120/200 S500 A90/150 S350 A-50/100 S300 A100/80 S400 A90/150 S300 A60/120 S350')
add('qiddiya', 'Qiddiya Speed Park', 'Grand Prix layout', 'Saudi Arabia', 'Qiddiya', 8156.71, 20, 'anticlockwise', 700, 30, False,
    'S900 A70/60 S300 A-60/50 S200 A90/45 S350 A-80/60 S250 A100/50 S400 A-50/90 S300 A90/55 S280 A-70/60 S220 A100/45 S350 A-60/70 S300 A90/60 S260 A-80/50 S240 A110/50 S400 A60/100 S300 A-40/80 S350 A80/70 S500')
add('las_vegas', 'Las Vegas Strip Circuit', 'Grand Prix layout', 'United States', 'Las Vegas, Nevada', 6173.95, 13, 'anticlockwise', 610, 3, True,
    'S1400 A90/35 S300 A-60/60 S250 A90/35 S900 A90/45 S500 A90/40 S300 A-90/35 S800 A90/40 S600')
add('jeddah', 'Jeddah Corniche Circuit', 'Grand Prix layout', 'Saudi Arabia', 'Jeddah', 6198.38, 19, 'anticlockwise', 5, 3, True,
    'S700 A60/60 S250 A-80/50 S200 A60/80 S300 A-90/55 S180 A100/45 S250 A-70/60 S200 A90/40 S300 A-60/80 S260 A80/50 S300 A-90/45 S200 A100/50 S350 A60/90 S400')


def build(c, ds=1.0):
    """The corner sequence as [['S', m] | ['A', deg, radius]], normalised to turn exactly 360 degrees anticlockwise"""
    toks = c['spec'].split()
    segs = []
    for t in toks:
        if t[0] == 'S':
            segs.append(['S', float(t[1:])])
        else:
            a, r = t[1:].split('/')
            segs.append(['A', float(a), float(r)])
    if c['reverse']:
        segs = [[s[0], -s[1], s[2]] if s[0] == 'A' else s for s in segs[::-1]]
    pos = sum(s[1] for s in segs if s[0] == 'A' and s[1] > 0)
    neg = -sum(s[1] for s in segs if s[0] == 'A' and s[1] < 0)
    net = 360.0
    if pos > neg:
        for s in segs:
            if s[0] == 'A' and s[1] > 0: s[1] *= (net + neg) / pos
    else:  # a layout that mostly turns right: bring it to -360 instead, then mirror at the end
        for s in segs:
            if s[0] == 'A' and s[1] < 0: s[1] *= (net + pos) / neg
        for s in segs:
            if s[0] == 'A': s[1] = -s[1]
    return segs


def _walk(segs, ds):
    """Points along segs every ~ds, as arrays x, y, heading"""
    xs, ys, hs = [0.0], [0.0], [0.0]
    x = y = h = 0.0
    for s in segs:
        if s[0] == 'S':
            n = max(1, int(round(s[1] / ds))); d = s[1] / n
            for _ in range(n):
                x += math.cos(h) * d; y += math.sin(h) * d; xs.append(x); ys.append(y); hs.append(h)
        else:
            a = math.radians(s[1]); r = s[2]; al = r * abs(a)
            n = max(1, int(round(al / ds))); da = a / n; d = al / n
            for _ in range(n):
                h += da / 2; x += math.cos(h) * d; y += math.sin(h) * d; h += da / 2
                xs.append(x); ys.append(y); hs.append(h)
    return np.array(xs), np.array(ys), np.array(hs)


def _end(segs):
    h = 0.0; x = y = 0.0; A = []
    for k, s in enumerate(segs):
        if s[0] == 'S':
            A.append((k, math.cos(h), math.sin(h))); x += math.cos(h) * s[1]; y += math.sin(h) * s[1]
        else:
            a = math.radians(s[1]); r = s[2]
            # the chord of the arc: heading at its middle, length 2 r sin(|a|/2)
            ch = 2 * r * math.sin(abs(a) / 2)
            x += math.cos(h + a / 2) * ch; y += math.sin(h + a / 2) * ch
            h += a
    return x, y, A


def layout_points(c, ds=2.0):
    segs = build(c)
    for _ in range(80):
        x, y, A = _end(segs)
        if math.hypot(x, y) < 0.05: break
        M = np.array([[a[1] for a in A], [a[2] for a in A]])
        d = M.T @ np.linalg.solve(M @ M.T, np.array([-x, -y]))
        for (k, _, _), dk in zip(A, d):
            segs[k][1] = max(15.0, segs[k][1] + dk)
    xs, ys, hs = _walk(segs, ds)
    P = np.column_stack([xs, ys])[:-1]
    # scale to the real lap length
    seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    f = c['lengthM'] / seg.sum()
    P *= f
    if c['direction'] == 'clockwise':
        P[:, 1] *= -1
    # resample every 1 m
    seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    sc = np.concatenate([[0.0], np.cumsum(seg)]); L = sc[-1]
    n = int(round(L)); s = np.linspace(0, L, n, endpoint=False)
    loop = np.vstack([P, P[:1]])
    Q = np.column_stack([np.interp(s, sc, loop[:, 0]), np.interp(s, sc, loop[:, 1])])
    return Q, L / n
