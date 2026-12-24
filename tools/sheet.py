import sys; from PIL import Image
d,names,cols=sys.argv[1],sys.argv[2].split(','),int(sys.argv[3]); ims=[Image.open(f'{d}/{n}.png').convert('RGB') for n in names]; w,h=ims[0].size; o=Image.new('RGB',(w*cols,h*((len(ims)+cols-1)//cols)))
for i,m in enumerate(ims): o.paste(m,((i%cols)*w,(i//cols)*h))
if len(sys.argv)>4: s=float(sys.argv[4]); o=o.resize((int(o.width*s),int(o.height*s)))
o.save(f'{d}/sheet.png')
