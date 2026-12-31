from lib import *
def build(kind):
    reset();M=standard(kind)
    dach=mat('dach',(.36,.115,.055),.75,noise=.35,scale=2.2,bump=.3,bscale=30);sockel=mat('so',(.33,.32,.31),.9,noise=.2,bump=.4)
    # Haus
    w=box(0,8.6,0,7,0,5.0,M['putz']);box(-.02,8.62,-.025,7.02,0,.38,sockel)
    me=D.meshes.new('g');me.from_pydata([(0,0,5),(0,7,5),(0,3.5,7.1),(8.6,0,5),(8.6,7,5),(8.6,3.5,7.1)],[],[(0,1,2),(3,5,4)]);obj(me,M['putz'])
    tiles(-.45,9.05,-.6,4.66,3.5,7.12,dach);box(-.45,9.05,-.63,-.55,4.52,4.68,M['holz']);tiles(-.45,9.05,7.6,4.66,3.5,7.12,dach)
    tube([(x,3.5,7.2) for x in np.linspace(-.47,9.07,40)],.11,dach)
    for xx in(-.45,9.05):tube([(xx,-.6,4.62),(xx,3.5,7.08)],.06,M['holz'])
    tube([(-.5,-.70,4.60),(9.1,-.70,4.60)],.065,M['steel']);tube([(8.45,-.70,4.58),(8.45,-.07,4.25),(8.45,-.07,.1)],.04,M['steel'])
    ka=mat('ka',(.42,.16,.09),.9,noise=.3,scale=6,bump=.5);box(6.6,7.25,3.9,4.5,6.4,8.0,ka);box(6.53,7.32,3.83,4.57,7.95,8.05,M['beton'])
    # Fenster
    window(w,5.9,7.5,.95,2.25,0,M,2);window(w,6.0,7.4,3.05,4.25,0,M,2)
    window(w,1.9,2.9,2.80,4.35,0,M,1,False);window(w,3.3,4.4,2.80,4.35,0,M,1,False);window(w,3.55,5.0,.15,2.3,0,M,2,False)
    for a,b in((5.45,5.85),(7.45,7.85)):box(a,b,-.05,-.015,3.05,4.25,M['holz'],.01)
    # Balkon
    box(1.0,5.4,-1.55,0,2.58,2.76,M['beton'],.015)
    for x in(1.12,5.28):box(x-.06,x+.06,-1.5,-1.38,0,2.6,M['holz'],.01)
    for z in(2.95,3.82):tube([(1.03,0,z),(1.03,-1.5,z),(5.37,-1.5,z),(5.37,0,z)],.022,M['steel'])
    for x in np.arange(1.03,5.4,.124):tube([(x,-1.5,2.76),(x,-1.5,3.82)],.008,M['steel'])
    for y in np.arange(-1.4,0,.124):
        for x in(1.03,5.37):tube([(x,y,2.76),(x,y,3.82)],.008,M['steel'])
    for cx in(2.28,4.09):module(cx,-1.55,3.90,1.76,1.13,.27,M)
    # Terrasse
    for i in range(12):
        for j in range(5):box(.25+i*.62,.25+i*.62+.605,-3.1+j*.62,-3.1+j*.62+.605,-.03,.035,M['stein'],.008)
    bat=battery(1.55,-.12,.035,.72,.36,1.15,M)
    tube([(1.91,-1.80,2.82),(1.91,-1.62,2.52),(1.91,-.30,2.42),(1.91,-.30,1.18)],.016,M['kabel'])
    tube([(2.27,-.2,.55),(2.9,-.04,.55),(3.2,-.03,.55)],.014,M['kabel']);box(3.16,3.32,-.06,0,.47,.63,M['frame'],.012)
    # Blumen und Büsche
    for x in(5.5,6.5,7.5,8.4):bush(x,-.75,.42,.48,M['laub'],5000)
    for x in(6.0,7.0,8.0):bush(x,-.95,.36,.32,M['bluete'],900,.035)
    for x in(-.6,-1.2):bush(x,.6,.6,.7,M['laub2'],7000)
    # Holzmast mit Hausanschluss
    pol=mat('po',(.20,.14,.09),.9,noise=.4,scale=5,bump=.5);px,py=-6.0,1.5
    tube([(px,py,0),(px,py,6.0)],.11,pol);box(px-.75,px+.75,py-.05,py+.05,5.45,5.57,pol)
    for k in(-.62,0,.62):tube([(px+k,py,5.57),(px+k,py,5.72)],.04,M['frame']);tube(haengen((px+k,py,5.72),(px-34+k,py+30,6.6),1.1),.011,M['kabel'])
    z=(.02,-.05,4.42);netz=haengen((px+.2,py-.05,5.30),z,.55);tube(netz,.018,M['kabel']);box(-.05,.05,-.12,.0,4.33,4.5,M['steel'],.01)
    tube([(px-34,py+30,0),(px-34,py+30,7)],.12,pol)
    # Garten
    pl=box(-300,300,-20,400,-1,-.005,M['erde']);grass(-13,15,-15,16,420000,M['gras'],holes=[(.2,7.75,-3.15,0),(0,8.6,0,7)])
    T=[tree(6,2.2,M['bark'],M['laub'],42000),tree(7,2.6,M['bark'],M['laub2'],42000)]
    place(T[0],(-9.6,4.5,0),.95,1);place(T[1],(12.6,3.5,0),1.05,2);hedge(-13,-1.5,8.6,9.5,1.5,M['laub2'],90000);hedge(9.6,16,8.6,9.5,1.5,M['laub2'],50000)
    for i in range(46):x=-75+i*3.6+R.uniform(-1.2,1.2);place(T[i%2],(x,R.uniform(42,70),-.3),R.uniform(1.0,1.8),i)
    huegel(M,1)
    if kind!='tag':
        k=1 if kind=='nacht' else .5;lamp((3.0,-.35,2.35),28*k);lamp((6.7,-.5,2.6),12*k);lamp((4.2,-2.0,.5),8*k);lamp((3.0,-.7,4.2),10*k)
    camera(-4.6,-19,1.75,24,1.5,-.75)
    P=lambda q:[proj(p) for p in q]
    return dict(pv=P([(1.91,-1.80,2.82),(1.91,-1.62,2.52),(1.91,-.30,2.42),(1.91,-.30,1.18)]),haus=P([(2.27,-.2,.55),(2.9,-.04,.55),(3.24,-.03,.55)]),netz=P(netz[::3]+[netz[-1]]),akku=P(bat))
