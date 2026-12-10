# Genera ui_data.js: rectangulos (pixel art, celda de 10 px) del fondo 1480x900 para pacman_ui.jsx
import random, math, json
random.seed(11)
C=10; GW=148; GH=90
def hx(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def tohex(t): return '#%02x%02x%02x'%t
def mix(a,b,t):
    A,B=hx(a),hx(b); return tohex(tuple(round(A[i]+(B[i]-A[i])*t) for i in range(3)))

# ---- cielo: 4 franjas con borde punteado ----
bands=[(0,'#070b24'),(22,'#090f2c'),(45,'#0b1334'),(67,'#0e173d')]
sky=[[0,0,GW*C,GH*C,bands[0][1]]]
for k in range(1,len(bands)):
    r0,col=bands[k]; prev=bands[k-1][1]
    sky.append([0,r0*C,GW*C,(GH-r0)*C,col])
    for i in range(GW):
        if ((i//2)+random.randint(0,1)*0)%2==0 and random.random()<0.92:
            sky.append([i*C,(r0-1)*C,C,C,col])
        elif random.random()<0.5:
            sky.append([i*C,r0*C,C,C,prev])

occ=set()
def mark(cells,m=1):
    for (i,j) in cells:
        for a in range(-m,m+1):
            for b in range(-m,m+1): occ.add((i+a,j+b))
def free(cells,m=1):
    return all((i+a,j+b) not in occ for (i,j) in cells for a in range(-m,m+1) for b in range(-m,m+1))

# ---- planetas ----
def planet(name,cx,cy,R,pal,ring=None,ringlen=0,craters=(),L=(-0.55,-0.83)):
    cells={}
    for dy in range(-R-1,R+2):
        for dx in range(-R-1,R+2):
            if dx*dx+dy*dy<=R*R+R*0.6:
                s=(dx*L[0]+dy*L[1])/max(R,1)
                t=0 if s>0.45 else 1 if s>0.0 else 2 if s>-0.45 else 3
                cells[(cx+dx,cy+dy)]=pal[t]
    for (dx,dy,w,h,ci) in craters:
        for a in range(w):
            for b in range(h):
                if (cx+dx+a,cy+dy+b) in cells: cells[(cx+dx+a,cy+dy+b)]=pal[ci]
    if ring:
        for dx in range(-ringlen,ringlen+1):
            dy=round(dx*0.18)
            cells[(cx+dx,cy+dy)]=ring
            if abs(dx)>R and abs(dx)<ringlen-1: cells[(cx+dx,cy+dy+1)]=mix(ring,'#0e173d',0.35)
    mark(cells.keys(),1)
    rects=[]
    rows={}
    for (i,j),c in cells.items():
        if 0<=i<GW and 0<=j<GH: rows.setdefault(j,{})[i]=c
    for j in sorted(rows):
        xs=sorted(rows[j]); i=0
        while i<len(xs):
            k=i
            while k+1<len(xs) and xs[k+1]==xs[k]+1 and rows[j][xs[k+1]]==rows[j][xs[i]]: k+=1
            rects.append([xs[i]*C,j*C,(xs[k]-xs[i]+1)*C,C,rows[j][xs[i]]]); i=k+1
    return {'name':name,'rects':rects}
Y=['#FFE96B','#F2D200','#C9A800','#8A6E00']
T=['#A6EAF2','#5CC0D8','#3A97B4','#25708F']
G=['#86E3C3','#2BB58C','#1E8A6E','#14634F']
Rr=['#FF8A66','#F0603F','#D4412A','#A62B1A']
planets=[
 planet('planeta_amarillo',13,21,6,Y,ring='#FF8A66',ringlen=11,craters=[(-2,-2,2,1,3),(1,2,1,1,3)]),
 planet('planeta_turquesa',126,22,6,T,craters=[(-1,-1,2,1,3),(2,2,1,1,3)]),
 planet('planeta_cian_pequeno',28,12,2,T),
 planet('planeta_verde',15,73,6,G,ring='#A6EAF2',ringlen=11,craters=[(-2,-1,1,1,3),(1,3,2,1,3)]),
 planet('planeta_rojo',139,78,13,Rr,craters=[(-6,-6,4,3,3),(2,2,3,3,3),(-3,6,2,2,3),(6,-7,2,1,3),(-8,1,2,1,3)]),
 planet('luna_amarilla',118,45,1,Y),
]
# cubito rojo
cube=[]
for (i,j,c) in [(34,78,'#E8452A'),(35,78,'#B8321C'),(34,79,'#B8321C'),(35,79,'#8A2415')]:
    cube.append([i*C,j*C,C,C,c])
mark([(34,78),(35,78),(34,79),(35,79)],1)
planets.append({'name':'cubito_rojo','rects':cube})

# ---- estrellas ----
WHITE='#FFFFFF'; BRIGHT=['#FFFFFF','#A6EAF2','#FF8A66','#FFE96B','#86E3C3','#8890C8']
DIM=['#3A4680','#5A66A8','#8890C8']
stars=[]
def add(i,j,c): stars.append([i*C,j*C,C,C,c])
def band(j): return j<15 or j>=82
def place(kind,count):
    n=0; tries=0
    while n<count and tries<20000:
        tries+=1
        i=random.randint(2,GW-3); j=random.randint(2,GH-3)
        if kind=='dot':
            cells=[(i,j)]
        elif kind=='small':
            cells=[(i,j),(i-1,j),(i+1,j),(i,j-1),(i,j+1)]
        else:
            cells=[(i,j),(i-1,j),(i+1,j),(i,j-1),(i,j+1),(i-2,j),(i+2,j),(i,j-2),(i,j+2)]
        if band(j):
            if kind=='big': continue
            if random.random()<0.82: continue
        if not free(cells,1 if kind!='dot' else 0): continue
        if kind=='dot':
            c=random.choice(DIM) if random.random()<0.7 else random.choice(BRIGHT)
            if band(j): c=random.choice(DIM)
            add(i,j,c)
        else:
            c=random.choice(BRIGHT)
            if band(j): c=random.choice(['#8890C8','#A6EAF2'])
            arm=mix(c,'#0e173d',0.45)
            add(i,j,c)
            for (a,b) in cells[1:5]: add(a,b,arm)
            if kind=='big':
                far=mix(c,'#0e173d',0.7)
                for (a,b) in cells[5:]: add(a,b,far)
        mark(cells,0 if kind=='dot' else 1); n+=1
place('big',34); place('small',92); place('dot',330)
data={'sky':sky,'stars':stars,'planets':planets}
open('ui_data.js','w').write('var UI_DATA = '+json.dumps(data,separators=(',',':'))+';\n')
print(len(sky),len(stars),[ (p['name'],len(p['rects'])) for p in planets])
