import sys,json,os,subprocess,urllib.request,concurrent.futures as cf
B='dl'
def get(url):
    return subprocess.run(['curl','-sfL','--retry','3',url],capture_output=True).stdout
def tex(a,res='1k',maps=('Diffuse','nor_gl','Rough','AO','Displacement')):
    os.makedirs(f'{B}/tex/{a}',exist_ok=True)
    jf=f'{B}/tex/{a}/files.json'
    if not os.path.exists(jf): open(jf,'wb').write(get(f'https://api.polyhaven.com/files/{a}'))
    d=json.load(open(jf)); out=[]
    for m in maps:
        if m not in d: out.append(f'-{m}'); continue
        f=d[m][res]; ext='png' if (m=='Displacement' and 'png' in f) else 'jpg'
        if ext not in f: ext=list(f)[0]
        p=f'{B}/tex/{a}/{m}_{res}.{ext}'
        if not os.path.exists(p): subprocess.run(['curl','-sfL','--retry','3','-o',p,f[ext]['url']])
        out.append(m+str(os.path.getsize(p)//1024))
    return a,out
def model(a,res='1k'):
    os.makedirs(f'{B}/models/{a}/textures',exist_ok=True)
    jf=f'{B}/models/{a}/files.json'
    if not os.path.exists(jf): open(jf,'wb').write(get(f'https://api.polyhaven.com/files/{a}'))
    d=json.load(open(jf))['gltf'][res]['gltf']
    L=[(f'{B}/models/{a}/{a}.gltf',d['url'])]+[(f'{B}/models/{a}/{k}',v['url']) for k,v in d['include'].items()]
    for p,u in L:
        os.makedirs(os.path.dirname(p),exist_ok=True)
        if not os.path.exists(p): subprocess.run(['curl','-sfL','--retry','3','-o',p,u])
    return a,sum(os.path.getsize(p) for p,_ in L)//1024
if __name__=='__main__':
    kind,res=sys.argv[1],sys.argv[2]
    fn={'tex':lambda a:tex(a,res),'diff':lambda a:tex(a,res,('Diffuse',)),'model':lambda a:model(a,res)}[kind]
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(lambda a:(a,)+tuple([fn(a)] if True else []),sys.argv[3:]):
            print(r[1])
