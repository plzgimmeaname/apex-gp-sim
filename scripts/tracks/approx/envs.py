"""
The environment of each approximate circuit that stands in for a Formula 1 venue (see scenery.py for what the keys mean):
the land and sky-line round it, its buildings and trees, and, for the two night races, the light.

Distances are metres from the barrier; heights are metres above the circuit's mean road level; colours are sRGB.
Our own picture of each place: broad strokes (a harbour town on a hillside, a desert strip with a lit skyline, Styrian
meadows under alpine peaks), not a map of it.
"""
import math

import numpy as np

ENVS = {}


def pine(name, *cols):
    return [(name + str(i), c, 0.9) for i, c in enumerate(cols)]


# ---------------------------------------------------------------- Monaco: harbour town on a steep hillside
def monaco_landmarks(v):
    """Yachts in the harbour on the sea side of the circuit"""
    rng = v.rng
    n = np.array([-v.sdir[1], v.sdir[0]])
    white, deck = 'YachtWhite', 'YachtDeck'
    lat0, lat1 = -v.hx * 0.9, v.hx * 0.9
    yaw0 = math.atan2(n[1], n[0])
    for _ in range(46):
        s = v.s0 + rng.uniform(70, 330)
        t = rng.uniform(lat0, lat1)
        p = v.ctr + v.sdir * s + n * t
        yaw = yaw0 + rng.choice([0.0, 0.5, -0.5, math.pi / 2]) * rng.uniform(0.5, 1.0) + rng.normal(0, 0.05)
        L = rng.uniform(14, 40)
        W = L * 0.26
        v.soup.box(white, p[0], p[1], v.zsea - 0.8, L, W, 1.9, yaw)
        v.soup.box(deck, p[0], p[1], v.zsea + 1.1, L * 0.7, W * 0.92, 0.3, yaw)
        v.soup.box(white, p[0] - math.cos(yaw) * L * 0.08, p[1] - math.sin(yaw) * L * 0.08, v.zsea + 1.4, L * 0.38, W * 0.7, 2.0 + L * 0.03, yaw)
        if L > 28:
            v.soup.box(white, p[0] - math.cos(yaw) * L * 0.08, p[1] - math.sin(yaw) * L * 0.08, v.zsea + 3.4, L * 0.24, W * 0.5, 1.8, yaw)
    # a breakwater out in the bay
    q = v.ctr + v.sdir * (v.s0 + 420)
    v.soup.box('QuayStone', q[0], q[1], v.zsea - 1.0, v.hx * 1.8, 14.0, 4.0, math.atan2(n[1], n[0]))


ENVS['monaco'] = dict(
    sea=dict(angle=270, color='#1f7596', margin=38, drop=3.0),
    seabed='SeabedMat', near=(34, 'TerrPave'), cliff=(0.9, 'TerrRock'),
    bands=[(230, 'TerrScrub'), (9999, 'TerrRock')],
    hills=40, hill_scale=420, ramp=(90, 0.32, 60, 700), near_flat=14, blend=260,
    mountains=dict(amp=620, r0=1300, width=1700, scale=900, base=140),
    materials=[('TerrScrub', '#587a3f', 0.95), ('TerrRock', '#7f7a6c', 0.95), ('TerrPave', '#74726e', 0.9), ('SeabedMat', '#1d6384', 0.4),
               ('Bld1', '#eadbb9', 0.85), ('Bld2', '#dcb98c', 0.85), ('Bld3', '#f0e8d8', 0.85), ('Bld4', '#c98e69', 0.85),
               ('Bld5', '#f2cba2', 0.85), ('Bld6', '#b9c4cc', 0.85), ('RoofTerra', '#a8512f', 0.8), ('TreeG1', '#40712f', 0.9), ('TreeG2', '#56853b', 0.9),
               ('Trunk', '#4a3a2a', 0.9), ('PalmG', '#3f7d3a', 0.8), ('YachtWhite', '#f2f4f6', 0.35), ('YachtDeck', '#c8b27a', 0.7),
               ('QuayStone', '#8f8e87', 0.9)],
    zones=[
        dict(kind='buildings', name='town', pal=['Bld1', 'Bld2', 'Bld3', 'Bld4', 'Bld5', 'Bld6'], dmin=2.5, dmax=480, sp=21, p=0.8,
             w=(12, 21), dep=(12, 20), h=(11, 26), hgrad=0.5, hinland=0.7, hpow=1.3, roof='mixed', roof_mat='RoofTerra', parapet='Bld6',
             clear=3, slope=1.3, shore=3.0),
        dict(kind='trees', name='hill trees', style='broad', mat=['TreeG1', 'TreeG2'], trunk='Trunk', dmin=40, dmax=1100, sp=24, p=0.55,
             mask=(170, 0.5), size=(7, 13), slope=0.9, cap=2600),
        dict(kind='trees', name='palms', style='palm', mat=['PalmG'], trunk='Trunk', dmin=4.5, dmax=26, sp=26, p=0.4, size=(7, 11), cap=500),
    ],
    landmarks=monaco_landmarks,
    seat_a='#c8102e', seat_b='#f2f2f2', seat_c='#14214f',
)

# ---------------------------------------------------------------- Jeddah: the Red Sea corniche at night
JEDDAH_LIT = {
    'LitWarm': ('#2b2f36', '#ffcf8a', 1.5), 'LitCool': ('#24303a', '#9fd6ff', 1.4), 'LitWhite': ('#2a2d33', '#fff4e0', 1.3),
    'LitAmber': ('#2d2a26', '#ffb347', 1.4),
}
ENVS['jeddah'] = dict(
    sea=dict(angle=200, color='#17788f', margin=58, drop=4.0),
    seabed='Seabed', near=(30, 'Pave'), cliff=(0.8, 'Rock'),
    bands=[(40, 'SandA'), (9999, 'Rock')], patch=(380, 0.58, 'SandB', 22),
    hills=10, hill_scale=500, near_flat=40, blend=300,
    mountains=dict(amp=240, r0=2100, width=1500, scale=1000, base=20),
    materials=[('SandA', '#cbb184', 0.95), ('SandB', '#b9996b', 0.95), ('Rock', '#8d7b60', 0.95), ('Pave', '#6e6c68', 0.9), ('Seabed', '#17667d', 0.4),
               ('B1', '#dccdac', 0.85), ('B2', '#e8dfc9', 0.85), ('B3', '#c6b28c', 0.85), ('B4', '#f1ebdc', 0.85), ('PalmG', '#3f7d3a', 0.8),
               ('Trunk', '#5a4a38', 0.9), ('Scrub', '#7d8650', 0.95)],
    emissive=JEDDAH_LIT,
    zones=[
        dict(kind='buildings', name='low-rise', pal=['B1', 'B2', 'B3', 'B4'], dmin=5, dmax=520, sp=24, p=0.6, w=(11, 22), dep=(11, 22), h=(8, 22),
             hgrad=0.5, parapet='B3', clear=3, slope=0.8, shore=3.0),
        dict(kind='buildings', name='towers', pal=['LitWarm', 'LitCool', 'LitWhite', 'LitAmber'], dmin=90, dmax=1700, sp=95, p=0.35, w=(26, 46),
             dep=(26, 46), h=(70, 210), hpow=1.4, align=True, straight=True, slope=0.8, shore=6.0),
        dict(kind='trees', name='palms', style='palm', mat=['PalmG'], trunk='Trunk', dmin=4.5, dmax=45, sp=20, p=0.55, size=(8, 12), cap=900),
        dict(kind='trees', name='scrub', style='shrub', mat=['Scrub'], trunk='Trunk', dmin=60, dmax=1000, sp=42, p=0.4, size=(2, 4), cap=500),
    ],
    settings=dict(defaultTimeOfDay='night', nightLighting=dict(lampSpacingM=46, lampHeightM=13)),
    seat_a='#00a19a', seat_b='#f2f2f2', seat_c='#b8452f',
    board_cols=['#00a19a', '#f2f2f2', '#d8232a', '#f6c800', '#14214f'],
)

# ---------------------------------------------------------------- Las Vegas: a lit strip across the desert
def vegas_landmarks(v):
    """A lit dome and a dark pyramid hotel among the towers"""
    z = dict(sp=420, p=1.0, dmin=140, dmax=560, slope=0.4, cap=2)
    r = v.place(z, extra_r=140)
    if r is None:
        return
    pts, h, idx, dd, sg = r
    v.mat('DomeLit', '#1c1a33', 0.3, emit='#7a6dff', night=2.4)
    v.mat('PyramidBlack', '#15181d', 0.3, 0.4)
    v.mat('BeaconGold', '#2a2418', 0.4, emit='#ffd27a', night=3.0)
    p = pts[0]
    v.soup.ellipsoid('DomeLit', p[0], p[1], h[0] - 6, 62, 62, 64, 18, 10)
    if len(pts) > 1:
        q = pts[1]
        v.soup.box('PyramidBlack', q[0], q[1], h[1] - 2, 120, 120, 6, 0.0, 'hip', 96)
        v.soup.box('BeaconGold', q[0], q[1], h[1] + 98, 3, 3, 90, 0.0)


ENVS['las_vegas'] = dict(
    near=(30, 'Pave'), cliff=(0.9, 'RockB'),
    bands=[(110, 'Sand'), (330, 'RockB'), (9999, 'RockP')], patch=(420, 0.57, 'SandB', 40),
    hills=14, hill_scale=520, near_flat=30, blend=260,
    mountains=dict(amp=720, r0=1700, width=1800, scale=800, base=60),
    materials=[('Sand', '#b99a6c', 0.95), ('SandB', '#a88a5e', 0.95), ('RockB', '#785a47', 0.95), ('RockP', '#5d4b5e', 0.95),
               ('Pave', '#5f5e5b', 0.9), ('Casino1', '#d9c8a2', 0.8), ('Casino2', '#eadcc4', 0.8), ('Casino3', '#b7a68c', 0.8),
               ('HotelGlass', '#3c5669', 0.2), ('PalmG', '#3f7d3a', 0.8), ('Trunk', '#5a4a38', 0.9), ('Scrub', '#7a7d4c', 0.95)],
    emissive={'LitCool': ('#22303a', '#9fd6ff', 1.6), 'LitWarm': ('#2b2f36', '#ffcf8a', 1.6), 'NeonPink': ('#2a1020', '#ff3aa8', 2.4),
              'NeonBlue': ('#10202c', '#35b6ff', 2.4), 'NeonGold': ('#2a2410', '#ffc233', 2.2)},
    zones=[
        dict(kind='buildings', name='casinos', pal=['Casino1', 'Casino2', 'Casino3'], dmin=8, dmax=300, sp=64, p=0.7, w=(52, 112), dep=(46, 92),
             h=(15, 36), parapet='NeonGold', clear=6, slope=0.6),
        dict(kind='buildings', name='towers', pal=['LitCool', 'LitWarm', 'HotelGlass', 'HotelGlass', 'NeonBlue', 'NeonPink'], dmin=30, dmax=950,
             sp=80, p=0.24, w=(24, 50), dep=(24, 46), h=(60, 190), hpow=0.9, straight=True, slope=0.6),
        dict(kind='trees', name='palms', style='palm', mat=['PalmG'], trunk='Trunk', dmin=5, dmax=80, sp=24, p=0.4, size=(8, 13), cap=700),
        dict(kind='trees', name='scrub', style='shrub', mat=['Scrub'], trunk='Trunk', dmin=40, dmax=1500, sp=46, p=0.35, size=(2, 4.5), cap=700),
        dict(kind='trees', name='rocks', style='rock', mat=['RockB', 'RockP'], trunk='Trunk', dmin=80, dmax=1500, sp=70, p=0.25, size=(3, 8), cap=250),
    ],
    landmarks=vegas_landmarks,
    settings=dict(defaultTimeOfDay='night', nightLighting=dict(lampSpacingM=44, lampHeightM=13)),
    seat_a='#ff3aa8', seat_b='#35b6ff', seat_c='#f2f2f2',
    board_cols=['#ff3aa8', '#35b6ff', '#ffc233', '#f2f2f2', '#14141c'],
)

# ---------------------------------------------------------------- Spielberg: Styrian meadows under alpine peaks
SPIEL = dict(
    cliff=(0.85, 'Rock'),
    bands=[(150, 'Meadow'), (420, 'Forest'), (640, 'Rock'), (9999, 'Snow')], patch=(260, 0.63, 'Field', 30),
    hills=62, hill_scale=430, near_flat=22, blend=240, lump=1.6,
    mountains=dict(amp=1050, r0=1600, width=1900, scale=1100, base=140),
    materials=[('Meadow', '#628f3e', 0.95), ('Field', '#b3a557', 0.95), ('Forest', '#335d30', 0.95), ('Rock', '#8a8984', 0.95), ('Snow', '#f1f4f7', 0.8),
               ('Pine0', '#2f5d34', 0.9), ('Pine1', '#264f2c', 0.9), ('Pine2', '#3a6a38', 0.9), ('Trunk', '#4a3a2a', 0.9),
               ('ChaletW', '#e9e0d0', 0.85), ('ChaletB', '#b98a58', 0.85), ('ChaletC', '#d6c8a8', 0.85), ('RoofRed', '#8c3b2b', 0.8), ('RoofBrown', '#5d4232', 0.8),
               ('Barn', '#8c5a3a', 0.85)],
    zones=[
        dict(kind='trees', name='pines', style='pine', mat=['Pine0', 'Pine1', 'Pine2'], trunk='Trunk', dmin=22, dmax=1500, sp=11, p=0.85,
             mask=(240, 0.5), size=(9, 19), hmax=470, slope=0.9, cap=5200),
        dict(kind='trees', name='lone trees', style='broad', mat=['Pine2', 'Meadow'], trunk='Trunk', dmin=14, dmax=500, sp=60, p=0.25, size=(7, 11), cap=250),
        dict(kind='buildings', name='chalets', pal=['ChaletW', 'ChaletB', 'ChaletC'], dmin=40, dmax=1000, sp=64, p=0.28, w=(10, 15), dep=(8, 11),
             h=(5, 8), roof='gable', roof_mat='RoofRed', align=False, mask=(180, 0.42), slope=0.4, clear=2),
        dict(kind='buildings', name='barns', pal=['Barn', 'ChaletB'], dmin=60, dmax=900, sp=140, p=0.2, w=(18, 26), dep=(10, 14),
             h=(6, 8), roof='gable', roof_mat='RoofBrown', align=False, slope=0.3),
    ],
    seat_a='#d8232a', seat_b='#14214f', seat_c='#f2f2f2',
    board_cols=['#d8232a', '#14214f', '#f6c800', '#f2f2f2', '#111418'],
)
for _i in ('spielberg', 'spielberg_south', 'spielberg_inner'):
    ENVS[_i] = SPIEL

# ---------------------------------------------------------------- Istanbul Park: dry hills over a sprawling city
def istanbul_landmarks(v):
    v.mat('MinaretW', '#ece6d8', 0.7)
    v.mat('MinaretCap', '#6c7680', 0.5, 0.4)
    z = dict(sp=380, p=1.0, dmin=240, dmax=1200, slope=0.5, cap=3)
    r = v.place(z, extra_r=100)
    if r is None:
        return
    pts, h, idx, dd, sg = r
    for p, hh in zip(pts, h):
        for dx, dy in ((-9, -9), (9, 9)):
            v.soup.prism('MinaretW', p[0] + dx, p[1] + dy, hh - 2, 1.6, 44, 8, top=False)
            v.soup.prism('MinaretW', p[0] + dx, p[1] + dy, hh + 30, 2.4, 1.2, 8)
            v.soup.cone('MinaretCap', p[0] + dx, p[1] + dy, hh + 42, 1.8, 11, 8)
        v.soup.ellipsoid('MinaretW', p[0], p[1], hh + 6, 17, 17, 14, 14, 6)
        v.soup.box('MinaretW', p[0], p[1], hh - 2, 28, 28, 10, 0.0)


ENVS['istanbul_park'] = dict(
    near=None, cliff=(0.8, 'Rock'),
    bands=[(60, 'Steppe'), (210, 'Dry'), (9999, 'Rock')], patch=(320, 0.57, 'SteppeB', 30),
    hills=52, hill_scale=440, near_flat=22, blend=250, lump=1.4,
    mountains=dict(amp=420, r0=1800, width=1600, scale=1000, base=60),
    materials=[('Steppe', '#9aa055', 0.95), ('SteppeB', '#7f8c48', 0.95), ('Dry', '#b09c66', 0.95), ('Rock', '#8a806f', 0.95),
               ('CityW', '#f1ece0', 0.85), ('CityC', '#d9cdb5', 0.85), ('CityP', '#e4cfc0', 0.85), ('RoofRed', '#a4482e', 0.8),
               ('Pine0', '#3a6a38', 0.9), ('Pine1', '#2f5d34', 0.9), ('Cypress', '#2d5230', 0.9), ('Trunk', '#4a3a2a', 0.9), ('Scrub', '#7d8650', 0.95)],
    zones=[
        dict(kind='buildings', name='city', pal=['CityW', 'CityC', 'CityP'], dmin=170, dmax=1700, sp=36, p=0.65, w=(14, 24), dep=(12, 22),
             h=(10, 34), hpow=1.3, roof='mixed', roof_mat='RoofRed', mask=(520, 0.48), slope=0.5),
        dict(kind='trees', name='pines', style='pine', mat=['Pine0', 'Pine1'], trunk='Trunk', dmin=26, dmax=1000, sp=24, p=0.55, mask=(170, 0.55),
             size=(8, 15), slope=0.7, cap=2400),
        dict(kind='trees', name='cypress', style='cypress', mat=['Cypress'], trunk='Trunk', dmin=12, dmax=200, sp=34, p=0.3, size=(9, 14), cap=250),
        dict(kind='trees', name='scrub', style='shrub', mat=['Scrub'], trunk='Trunk', dmin=15, dmax=900, sp=36, p=0.35, size=(2, 4), cap=700),
    ],
    landmarks=istanbul_landmarks,
    seat_a='#d8232a', seat_b='#f2f2f2', seat_c='#14214f',
    board_cols=['#d8232a', '#f2f2f2', '#14214f', '#f6c800', '#00a19a'],
)

# ---------------------------------------------------------------- Qiddiya: desert plateau, mesas and pale pavilions
ENVS['qiddiya'] = dict(
    cliff=(0.65, 'RockQ2'),
    bands=[(40, 'SandQ'), (140, 'SandR'), (9999, 'RockQ')], patch=(360, 0.58, 'SandR', 30),
    hills=22, hill_scale=520, near_flat=36, blend=260, lump=1.2,
    mountains=dict(amp=360, r0=900, width=1000, scale=720, mesa=7.0, base=10),
    materials=[('SandQ', '#d6a86f', 0.95), ('SandR', '#c58a54', 0.95), ('RockQ', '#a9663c', 0.95), ('RockQ2', '#8b502f', 0.95),
               ('Pavilion', '#f2f0ea', 0.6), ('PavGlass', '#6c8aa0', 0.2), ('PavDark', '#3a4047', 0.6), ('ShrubQ', '#6f7a46', 0.95), ('Trunk', '#5a4a38', 0.9)],
    zones=[
        dict(kind='trees', name='rocks', style='rock', mat=['RockQ', 'RockQ2', 'SandR'], trunk='Trunk', dmin=22, dmax=900, sp=34, p=0.32, size=(3, 10), cap=900),
        dict(kind='trees', name='shrubs', style='shrub', mat=['ShrubQ'], trunk='Trunk', dmin=22, dmax=1100, sp=40, p=0.3, size=(2, 4), cap=700),
        dict(kind='buildings', name='pavilions', pal=['Pavilion', 'PavGlass', 'Pavilion', 'PavDark'], dmin=70, dmax=900, sp=190, p=0.55, w=(44, 110),
             dep=(36, 80), h=(10, 34), slope=0.25, clear=4),
    ],
    seat_a='#f2f2f2', seat_b='#00a19a', seat_c='#14214f',
    board_cols=['#00a19a', '#f2f2f2', '#14214f', '#f6c800', '#d8232a'],
)

# ---------------------------------------------------------------- Watkins Glen: Finger Lakes woods
WG = dict(
    cliff=(0.9, 'Rock'),
    bands=[(110, 'GrassW'), (270, 'ForestG'), (9999, 'Rock')], patch=(240, 0.6, 'GrassWB', 25),
    hills=58, hill_scale=400, near_flat=26, blend=240, lump=1.6,
    mountains=dict(amp=340, r0=1500, width=1500, scale=900, base=80),
    materials=[('GrassW', '#5f8c3a', 0.95), ('GrassWB', '#74a044', 0.95), ('ForestG', '#2f5a2e', 0.95), ('Rock', '#7d7a72', 0.95),
               ('Leaf0', '#35672f', 0.9), ('Leaf1', '#2f5a2b', 0.9), ('Leaf2', '#4c7e37', 0.9), ('Leaf3', '#a8742c', 0.9), ('Pine0', '#25502c', 0.9),
               ('Trunk', '#4a3a2a', 0.9), ('HouseW', '#e9e2d3', 0.85), ('HouseB', '#b3402c', 0.85), ('HouseC', '#d7d0be', 0.85), ('RoofGrey', '#4a4c52', 0.8)],
    zones=[
        dict(kind='trees', name='woods', style='broad', mat=['Leaf0', 'Leaf1', 'Leaf2', 'Leaf0', 'Leaf3'], trunk='Trunk', dmin=14, dmax=1300, sp=11,
             p=0.85, mask=(210, 0.46), size=(9, 18), slope=0.9, cap=5000),
        dict(kind='trees', name='conifers', style='pine', mat=['Pine0'], trunk='Trunk', dmin=20, dmax=900, sp=26, p=0.5, mask=(150, 0.5), size=(9, 15), cap=1200),
        dict(kind='buildings', name='farms', pal=['HouseW', 'HouseB', 'HouseC'], dmin=50, dmax=1000, sp=90, p=0.25, w=(10, 18), dep=(8, 12), h=(5, 8),
             roof='gable', roof_mat='RoofGrey', align=False, mask=(200, 0.45), slope=0.35),
    ],
    seat_a='#14214f', seat_b='#d8232a', seat_c='#f2f2f2',
)
for _i in ('watkins_glen', 'watkins_glen_short'):
    ENVS[_i] = WG

# ---------------------------------------------------------------- Okayama: green hills, paddies and tiled roofs
OK = dict(
    cliff=(0.9, 'Rock'),
    bands=[(35, 'Paddy'), (150, 'Hill'), (9999, 'ForestJ')], patch=(190, 0.5, 'PaddyB', 20),
    hills=48, hill_scale=380, near_flat=24, blend=230, lump=1.2,
    mountains=dict(amp=430, r0=1300, width=1500, scale=800, base=60),
    materials=[('Paddy', '#8fb04a', 0.95), ('PaddyB', '#a9c25a', 0.95), ('Hill', '#4f7d3c', 0.95), ('ForestJ', '#2c5c33', 0.95), ('Rock', '#7f7c74', 0.95),
               ('LeafJ0', '#3a7a3a', 0.9), ('LeafJ1', '#2e6a35', 0.9), ('LeafJ2', '#4c8a40', 0.9), ('PineJ', '#2a5a35', 0.9), ('Trunk', '#4a3a2a', 0.9),
               ('WallJ0', '#ece9e1', 0.85), ('WallJ1', '#d6d0c4', 0.85), ('WallJ2', '#bfb5a2', 0.85), ('Kawara', '#394655', 0.7), ('KawaraB', '#5b4a3a', 0.7)],
    zones=[
        dict(kind='trees', name='woods', style='broad', mat=['LeafJ0', 'LeafJ1', 'LeafJ2'], trunk='Trunk', dmin=14, dmax=1200, sp=12, p=0.8,
             mask=(200, 0.47), size=(8, 15), slope=0.9, cap=4200),
        dict(kind='trees', name='pines', style='pine', mat=['PineJ'], trunk='Trunk', dmin=18, dmax=900, sp=24, p=0.5, mask=(160, 0.52), size=(8, 14), cap=1300),
        dict(kind='buildings', name='houses', pal=['WallJ0', 'WallJ1', 'WallJ2'], dmin=40, dmax=800, sp=32, p=0.35, w=(8, 13), dep=(7, 10), h=(4.5, 7),
             roof='hip', roof_mat='Kawara', mask=(260, 0.55), slope=0.3, clear=2),
    ],
    seat_a='#d8232a', seat_b='#f2f2f2', seat_c='#14214f',
)
for _i in ('okayama', 'okayama_piper', 'okayama_drift'):
    ENVS[_i] = OK
