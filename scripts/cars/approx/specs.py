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
