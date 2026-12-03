"""
Specs of the cars librecorsa.org hosts besides the two prototypes, for approx_car.py: the real wheelbase, track and tyre
sizes from each car's physics (src/lib/sim/*/*Config.ts), and a rough body envelope. Our own low-poly stand-ins.
kind: open (open-wheeler), gt, proto, coupe, wedge (mid-engine or hatch with a low nose), classic.
"""
# id: wheelbase, track F, track R, tyre radius F, R, tyre half-width F, R, length, width, height, kind, paint, accent
C = {}
def add(i, wb, tf, tr, rf, rr, hf, hr, L, W, H, kind, paint, accent='#111111', **kw):
    C[i] = dict(id=i, wb=wb, tf=tf, tr=tr, rf=rf, rr=rr, hf=hf, hr=hr, L=L, W=W, H=H, kind=kind, paint=paint, accent=accent, **kw)

add('f1-2007', 3.131, 1.46, 1.40, .33, .33, .135, .17, 4.95, 1.8, .96, 'open', '#c8102e', '#f2f2f2')
add('amg-gt3', 2.65, 1.75, 1.72, .34, .3525, .1575, .1625, 4.57, 2.0, 1.2, 'gt', '#d9dde3', '#222222', deck=.88, c0=.30, c1=.78)
add('bmw-m4-gt3', 2.65, 1.75, 1.72, .34, .3525, .1575, .1625, 4.85, 2.0, 1.22, 'gt', '#1c4bb8', '#e8e8e8', deck=.9, c0=.33, c1=.80)
add('mtr-496r', 2.80, 1.54, 1.55, .34, .355, .145, .17, 4.7, 1.92, 1.04, 'proto', '#0a7d5a', '#111111')
add('lc-lmdh', 3.148, 1.691, 1.629, .36, .365, .15, .17, 5.1, 2.0, 1.06, 'proto', '#b4ff00', '#111111')
add('liana', 2.46, 1.428, 1.432, .288, .288, .0925, .0925, 4.1, 1.69, 1.48, 'coupe', '#9aa3ad', '#222222', deck=.88, c0=.30, c1=.86)
add('nissan-r33-jgtc', 2.72, 1.56, 1.535, .3606, .3606, .1575, .165, 4.6, 1.82, 1.32, 'coupe', '#1a3ca8', '#f2f2f2', deck=.8, c0=.34, c1=.80)
add('nissan-r32-jtcc', 2.615, 1.584, 1.52, .342, .342, .1325, .1325, 4.5, 1.72, 1.33, 'coupe', '#c81818', '#f2f2f2', deck=.82, c0=.32, c1=.82)
add('bmw-m1-procar', 2.53, 1.825, 1.829, .295, .295, .1175, .125, 4.36, 1.82, 1.14, 'wedge', '#f2f2f2', '#1c4bb8', deck=.78, c0=.40, c1=.74)
add('vw-scirocco-gtx', 2.41, 1.404, 1.372, .2475, .2475, .0975, .0975, 3.98, 1.62, 1.3, 'wedge', '#e8b808', '#111111', deck=.8, c0=.40, c1=.92)
add('chaparral-2d', 2.311, 1.422, 1.346, .325, .335, .1175, .1525, 4.2, 1.8, .95, 'proto', '#f2f2f2', '#1c4bb8')
add('chaparral-2d-67', 2.311, 1.422, 1.346, .325, .335, .1175, .1525, 4.2, 1.8, .95, 'proto', '#e8e8e8', '#c81818')
add('porsche-934-rsr', 2.296, 1.43, 1.501, .299, .31, .13, .17, 4.2, 1.78, 1.3, 'classic', '#f2f2f2', '#c81818', deck=.82, c0=.30, c1=.78)

# the 2007 teams: id -> (paint, accent)
TEAMS_2007 = {
    'ferrari': ('#c8102e', '#f2f2f2'), 'mclaren': ('#b8bcc2', '#d8232a'), 'bmw-sauber': ('#f2f2f2', '#1c4bb8'),
    'renault': ('#f6c800', '#1c4bb8'), 'williams': ('#101828', '#f2f2f2'), 'toyota': ('#f2f2f2', '#d8232a'),
    'red-bull': ('#14213d', '#d8232a'), 'toro-rosso': ('#1c3a8a', '#d8232a'), 'honda': ('#f2f2f2', '#d8232a'),
    'spyker': ('#e8650a', '#f2f2f2'), 'super-aguri': ('#f2f2f2', '#d8232a'),
}

# Liveries of the approximate cars, colours and shapes only: no logos, team names or sponsors, and no real team's design.
# car id: [(id, name, paint, accent, third, patterns, race number)], the first the car's own model (its default livery).
# patterns: stripe (a centre stripe down bonnet, roof and boot, edged in the third colour), side (a flank stripe), duo (the
# lower body in the accent colour), nose (a front end in the accent colour), roof (a roof in the accent colour)
L = {}
def lv(car, *rows):
    L[car] = [dict(id=r[0], name=r[1], paint=r[2], accent=r[3], third=r[4], pat=r[5], num=r[6]) for r in rows]

lv('amg-gt3',
   ('silver_teal', 'Silver and teal', '#d9dde3', '#222831', '#00a19a', 'stripe', 9),
   ('crimson_works', 'Crimson works', '#b3121f', '#f2f2f2', '#111111', 'stripe+side', 12),
   ('night_orange', 'Night and orange', '#14161c', '#ff7a00', '#f2f2f2', 'side+nose', 27),
   ('azure_duo', 'Azure and gold', '#1c4bb8', '#f6c800', '#f2f2f2', 'duo', 44),
   ('lime_pulse', 'Lime pulse', '#b4ff00', '#111418', '#f2f2f2', 'stripe+duo', 66),
   ('ivory_green', 'Ivory and green', '#eae6d6', '#0a6b45', '#d4af37', 'side+roof', 5))
lv('bmw-m4-gt3',
   ('bavarian_blue', 'Blue with white stripe', '#1c4bb8', '#e8e8e8', '#d8232a', 'stripe', 7),
   ('jet_black', 'Jet black and red', '#0f1115', '#e30613', '#f2f2f2', 'side', 31),
   ('frozen_white', 'Frozen white', '#f2f2f2', '#1c4bb8', '#d8232a', 'stripe+side', 18),
   ('sunset', 'Sunset duo', '#ff6a13', '#111111', '#f2f2f2', 'duo', 52),
   ('mint_run', 'Mint and navy', '#2bd4a5', '#14214f', '#f2f2f2', 'nose+side', 91),
   ('wine_gold', 'Wine and gold', '#6b0f2b', '#d4af37', '#f2f2f2', 'stripe', 3))
lv('mtr-496r',
   ('emerald', 'Emerald', '#0a7d5a', '#f2f2f2', '#111111', 'stripe', 96),
   ('solar_yellow', 'Solar yellow', '#f6c800', '#111111', '#f2f2f2', 'side+nose', 14),
   ('pearl_red', 'Pearl and red', '#f2f2f2', '#d8232a', '#111111', 'stripe+side', 22),
   ('midnight', 'Midnight and cyan', '#10162b', '#29ccf5', '#f2f2f2', 'side', 8),
   ('copper', 'Copper duo', '#b8662f', '#111418', '#f2f2f2', 'duo', 63),
   ('violet', 'Violet', '#5b2a86', '#f6c800', '#f2f2f2', 'stripe+nose', 37))
lv('lc-lmdh',
   ('volt', 'Volt', '#b4ff00', '#111418', '#f2f2f2', 'stripe', 1),
   ('ice_cyan', 'Ice and cyan', '#eef2f6', '#00b3cc', '#12161e', 'stripe+side', 2),
   ('rosso', 'Rosso and gold', '#c40814', '#f2c200', '#111419', 'nose+side', 51),
   ('cobalt', 'Cobalt and sky', '#0042b0', '#29ccf5', '#10141d', 'duo', 8),
   ('graphite_gold', 'Graphite and gold', '#2a2d33', '#d4af37', '#f2f2f2', 'stripe', 35),
   ('magenta', 'Magenta', '#c2185b', '#f2f2f2', '#111111', 'side+roof', 99))
lv('liana',
   ('ice_silver', 'Ice silver', '#9aa3ad', '#222831', '#d8232a', 'side', 106),
   ('rally_blue', 'Rally blue and gold', '#1d3f9c', '#f6c800', '#f2f2f2', 'stripe+side', 4),
   ('racing_green', 'Racing green and cream', '#0d5634', '#f0e6c8', '#f6c800', 'stripe', 11),
   ('orange_black', 'Orange and black', '#ff6a13', '#111418', '#f2f2f2', 'duo', 25),
   ('taxi_yellow', 'Taxi yellow', '#f6c800', '#111418', '#f2f2f2', 'side', 70),
   ('red_white', 'Red and white', '#d8232a', '#f2f2f2', '#111418', 'stripe+roof', 33))
lv('nissan-r33-jgtc',
   ('deep_blue', 'Deep blue', '#1a3ca8', '#f2f2f2', '#d8232a', 'stripe', 23),
   ('gunmetal', 'Gunmetal and red', '#4a4f57', '#d8232a', '#f2f2f2', 'side', 2),
   ('white_red', 'White and red', '#f2f2f2', '#d8232a', '#14214f', 'stripe+side', 3),
   ('gold_black', 'Gold and black', '#d4af37', '#111418', '#f2f2f2', 'duo', 12),
   ('purple', 'Purple', '#5b2a86', '#f2f2f2', '#f6c800', 'nose+side', 8),
   ('teal', 'Teal and white', '#00897b', '#f2f2f2', '#111418', 'stripe', 38))
lv('nissan-r32-jtcc',
   ('red_white', 'Red and white', '#c81818', '#f2f2f2', '#111418', 'stripe', 1),
   ('silver_blue', 'Silver and blue', '#b8bcc2', '#1c4bb8', '#f2f2f2', 'side', 24),
   ('black_gold', 'Black and gold', '#111418', '#d4af37', '#f2f2f2', 'stripe+side', 5),
   ('yellow_black', 'Yellow and black', '#f6c800', '#111418', '#f2f2f2', 'duo', 16),
   ('green_white', 'Green and white', '#0d7a3e', '#f2f2f2', '#111418', 'nose+side', 20),
   ('orange', 'Orange', '#ff6a13', '#14214f', '#f2f2f2', 'stripe+roof', 41))
lv('bmw-m1-procar',
   ('white_tricolour', 'White with blue and red', '#f2f2f2', '#1c4bb8', '#d8232a', 'side', 80),
   ('papaya', 'Papaya', '#ff7a00', '#111418', '#f2f2f2', 'stripe', 5),
   ('black_gold', 'Black and gold', '#111418', '#d4af37', '#f2f2f2', 'side+nose', 1),
   ('silver_red', 'Silver and red', '#b8bcc2', '#d8232a', '#111418', 'stripe+side', 12),
   ('lemon', 'Lemon and navy', '#f6e000', '#14214f', '#f2f2f2', 'duo', 33),
   ('forest', 'Forest green', '#0d5634', '#f0e6c8', '#f6c800', 'stripe', 9))
lv('vw-scirocco-gtx',
   ('sunburst', 'Sunburst', '#e8b808', '#111111', '#d8232a', 'side', 19),
   ('rally_red', 'Rally red', '#d8232a', '#f2f2f2', '#111418', 'stripe', 7),
   ('ice_blue', 'Ice blue', '#7fc4ee', '#14214f', '#f2f2f2', 'stripe+side', 14),
   ('stealth', 'Stealth black', '#14161a', '#ff7a00', '#f2f2f2', 'side+nose', 66),
   ('pine', 'Pine and cream', '#0d5634', '#f0e6c8', '#f6c800', 'duo', 28),
   ('orange', 'Orange', '#ff6a13', '#111418', '#f2f2f2', 'stripe+roof', 3))
lv('chaparral-2d',
   ('white_blue', 'White and blue', '#f2f2f2', '#1c4bb8', '#d8232a', 'stripe', 66),
   ('sebring_red', 'Red and white', '#c81818', '#f2f2f2', '#111418', 'side', 7),
   ('black_silver', 'Black and silver', '#14161a', '#b8bcc2', '#f2f2f2', 'stripe+nose', 2),
   ('sunshine', 'Sunshine', '#f6c800', '#111418', '#d8232a', 'side', 11),
   ('british_green', 'Racing green', '#0d5634', '#f0e6c8', '#f6c800', 'stripe', 15),
   ('sky', 'Sky blue', '#6fb5e0', '#f2f2f2', '#14214f', 'nose+side', 40))
lv('chaparral-2d-67',
   ('white_red', 'White and red', '#e8e8e8', '#c81818', '#14214f', 'stripe', 7),
   ('blue_white', 'Blue and white', '#1c4bb8', '#f2f2f2', '#d8232a', 'side', 66),
   ('silver_black', 'Silver and black', '#b8bcc2', '#14161a', '#d8232a', 'stripe+side', 3),
   ('orange', 'Orange', '#ff6a13', '#111418', '#f2f2f2', 'nose+side', 21),
   ('green_gold', 'Green and gold', '#0d5634', '#d4af37', '#f2f2f2', 'stripe', 9),
   ('cream_red', 'Cream and red', '#eadfc2', '#b3121f', '#111418', 'side', 12))
lv('porsche-934-rsr',
   ('white_red', 'White and red', '#f2f2f2', '#c81818', '#14214f', 'side', 34),
   ('orange_navy', 'Orange and navy', '#ff7a00', '#14214f', '#f2f2f2', 'stripe+side', 6),
   ('yellow_black', 'Yellow and black', '#f6c800', '#111418', '#f2f2f2', 'duo', 17),
   ('silver_violet', 'Silver and violet', '#b8bcc2', '#5b2a86', '#f2f2f2', 'stripe', 9),
   ('blue_white', 'Blue and white', '#1c4bb8', '#f2f2f2', '#f6c800', 'side+nose', 59),
   ('black_red', 'Black and red', '#14161a', '#d8232a', '#f2f2f2', 'stripe+side', 2))
