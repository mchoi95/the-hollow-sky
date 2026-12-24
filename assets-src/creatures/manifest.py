"""python manifest.py : gathers what make.py measured into public/assets/creatures/manifest.json"""
import json, os, glob
TMP = '/tmp/claude-0/s/517447042431/scratchpad/creatures'; OUT = '/home/user/the-hollow-sky/public/assets/creatures'
ORDER = ['hart', 'wolf', 'sheep', 'hoarback', 'driftwhale', 'walker', 'crow', 'heron', 'fish']; DROP = ('view', 'name', 'lid_axis')
LOD = dict(hart=[18, 55], wolf=[16, 50], sheep=[14, 45], hoarback=[45, 130], driftwhale=[260], walker=[420], crow=[], heron=[], fish=[])
def main():
    C = {}
    for n in ORDER:
        f = f'{TMP}/{n}_info.json'
        if not os.path.exists(f) or not os.path.exists(f'{OUT}/{n}.glb'): continue
        i = json.load(open(f)); C[n] = {k: v for k, v in i.items() if k not in DROP}; C[n]['bytes'] = sum(os.path.getsize(f'{OUT}/{x}') for x in i['files'].values()); C[n]['lod_distance'] = LOD.get(n, [])
        if i.get('lid_axis'): C[n]['lid_axis'] = [round(x, 4) for x in i['lid_axis']]
    json.dump(dict(version=1, units='metres, seconds, m/s, degrees', up='+Y', forward='+Z', vertex_colour=dict(r='ambient occlusion', g='surface kind / 16', b='hair-card tip weight, 0 at the root to 1 at the tip'), kinds=dict(coat=0, horn=1, eye=2, lid=3, ear=4, tooth=5, mouth=6, prop=7, card=8), creatures=C), open(OUT+'/manifest.json', 'w'), indent=1)
    for n, c in C.items(): print(f"{n:10s} {c['triangles']}  bones {len(c['bones'])}  {c['bytes']/1024:.0f} KB  h {c['height']}  r {c['radius']}")
    print('folder %.2f MB'%(sum(os.path.getsize(x) for x in glob.glob(OUT+'/*'))/1048576))
if __name__ == '__main__': main()
