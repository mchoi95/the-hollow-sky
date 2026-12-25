"""manifest.py : describes everything that is really in public/assets/people right now."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *; from anims import MAP
OUT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../../public/assets/people'); RAW = WORK + '/raw/'
ABOUT = dict(rider_a=('The knight (a woman), road harness', 'player', 'woman'), rider_b=('The knight (a man), road harness', 'player', 'man'), rider_a_fine=('The knight (a woman), sky-metal harness', 'player', 'woman'), rider_b_fine=('The knight (a man), sky-metal harness', 'player', 'man'), oda=('Oda, bell-wright of Tolven', 'named', 'oldwoman'), hesk=('Hesk, smith of Tolven', 'named', 'smith'), marrin=('Marrin, captain of the watch', 'named', 'woman'), pim=('Pim, about nine', 'named', 'boy'), corvane=('Corvane, the bard', 'named', 'man'), teal=('Ysolde Reed, elder of Lowlantern', 'named', 'oldwoman'), noll=('Noll, a young fisher', 'named', 'man'), brannoch=('Brannoch, herder of the Skerrow', 'named', 'oldman'), isk=('Isk, a young herder', 'named', 'girl'),
             folk_1=('Villager, a woman in middle age', 'folk', 'woman'), folk_2=('Villager, a bearded man', 'folk', 'man'), folk_3=('Villager, an old man', 'folk', 'oldman'), folk_4=('Villager, a young woman', 'folk', 'girl'), unsaid=('The Unsaid', 'foe', 'hushed'), unsaid_shield=('The Unsaid, in armour', 'foe', 'hushed'), castellan=('The Castellan of Ashgrave', 'foe', 'hushed'))
TINT = dict(folk_1=dict(moss=[.30, .36, .22], madder=[.46, .20, .16], undyed=[.62, .56, .46]), folk_2=dict(woad=[.22, .31, .42], bark=[.40, .29, .19], ochre=[.56, .41, .19]), folk_3=dict(slate=[.33, .35, .38], russet=[.45, .25, .15], sage=[.38, .42, .31]), folk_4=dict(plum=[.38, .20, .30], teal=[.18, .36, .38], straw=[.64, .52, .30]))
EXPR = dict(smile=dict(smileL=.8, smileR=.75, cheekUpL=.7, cheekUpR=.7, squintL=.3, squintR=.3), fear=dict(browInnerUp=.75, browUpL=.65, browUpR=.6, mouthWide=.45, lipLowerDown=.3, jawOpen=.16, frownL=.2, frownR=.2), grief=dict(browInnerUp=1, frownL=.6, frownR=.6, squintL=.3, squintR=.3, mouthPress=.3), anger=dict(browDownL=1, browDownR=1, noseWrinkle=.6, frownL=.5, frownR=.5, squintL=.4, squintR=.4, lipUpperUp=.3))


def main():
    M = dict(version=1, note='Metres, +Y up, facing +Z, feet at y = 0. One skeleton for everybody. See docs/PEOPLE.md.', morphs=MORPHS, expressions=EXPR, characters={}, clips={})
    for id in CAST:
        f = f'{OUT}/{id}.glb'
        if not os.path.exists(f): continue
        r = json.load(open(f'{RAW}{id}.pack.json')); n, role, voice = ABOUT[id]; p = CAST[id]; t = {k: int(v) for k, v in r['tris'].items() if 'lod1' not in k}; l = {k: int(v) for k, v in r['tris'].items() if 'lod1' in k}; j, b = read_glb(RAW + id + '.glb'); top = max(max(j['accessors'][m['primitives'][0]['attributes']['POSITION']]['max'][1] for m in j['meshes'] if m['name'] in ('head', 'hair')), 0) * p.get('scale', 1.)
        c = dict(name=n, role=role, file=id + '.glb', bytes=os.path.getsize(f), height=round(top, 2), scale=p.get('scale', 1.), tris=sum(t.values()), trisLod1=sum(l.values()), parts=t, materials=r['materials'], textures=r['textures'], rest=p.get('rest', {}), voice=voice)
        if id in TINT: c['tint'] = dict(material='cloth_tint', variants=TINT[id])
        M['characters'][id] = c
    a = json.load(open(RAW + 'anims.json')); M['animFile'] = dict(file='anims.glb', bytes=os.path.getsize(OUT + '/anims.glb'), fps=30); M['clips'] = a; props = {}
    for q in ('sword', 'scabbard', 'kite_shield', 'sword_fine', 'scabbard_fine', 'kite_shield_fine', 'lantern', 'staff_bell'):
        if os.path.exists(f'{OUT}/{q}.glb'): props[q] = dict(file=q + '.glb', bytes=os.path.getsize(f'{OUT}/{q}.glb'), **json.load(open(f'{RAW}{q}.pack.json')).get('about', {}))
    M['props'] = props; json.dump(M, open(OUT + '/manifest.json', 'w'), indent=1); print(len(M['characters']), 'people', len(a), 'clips', sum(os.path.getsize(OUT + '/' + x) for x in os.listdir(OUT)), 'bytes in folder')


main()
