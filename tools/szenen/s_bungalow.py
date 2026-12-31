from lib import *
def build(kind):
    reset();M=standard(kind);M['frame']=M['frame_d']
    wh=mat('wh',(.80,.79,.77),.9,noise=.05,scale=.8,bump=.2,bscale=140);an=mat('an',(.10,.105,.11),.75,noise=.12,scale=1.4,bump=.15,bscale=100)
    w=box(0,11,0,7.5,0,3.15,wh);box(-1.1,11.5,-1.9,7.9,3.15,3.5,an,.02);box(-1.05,11.45,-1.85,7.85,3.12,3.16,M['holz'])
    # Holzverkleidung links, senkrechte Lamellen
    for i,x in enumerate(np.arange(.02,3.2,.105)):box(x,x+.092,-.045,0,.12,3.13,M['holz'],.006)
    window(w,3.7,8.4,.10,2.75,0,M,4,False);window(w,9.1,10.5,1.0,2.4,0,M,2)
    box(8.6,8.95,-1.75,-1.4,0,3.15,an);box(-.9,-.6,-1.75,-1.45,0,3.15,an)
    # Deck
    for i in range(24):box(-1.2,11.4,-3.4+i*.142,-3.4+i*.142+.134,.0,.10,M['holz'],.006)
    # Garten, Trittplatten
    box(-300,300,-20,400,-1,-.005,M['erde'])
    for i in range(6):box(-2.2-i*.95,-1.5-i*.95,-2.9-i*.05,-2.2-i*.05,-.02,.03,M['stein'],.01)
    grass(-13,17,-14,17,430000,M['gras'],holes=[(-1.2,11.4,-3.42,7.6),(-7.3,-1.45,-3.2,-2.2)])
    # Aufgeständerte Module im Garten
    for cx in(-5.55,-3.72):
        module(cx,.42,1.42,1.76,1.13,.0,M)
    bpy.context.view_layer.update()
    for o in [q for q in D.objects if q.type=='EMPTY']:o.rotation_euler=(-.62,0,0)
    for x in(-6.3,-4.63,-3.0):tube([(x,.44,1.38),(x,.95,0)],.03,M['alu']);tube([(x,.44,1.38),(x,-.24,.44)],.025,M['alu']);tube([(x,-.24,.44),(x,-.24,0)],.03,M['alu'])
    bat=battery(1.05,-.10,.10,.80,.38,1.3,M)
    pv=[(-3.0,-.24,.5),(-2.9,-.4,.06),(-1.3,-.5,.12),(.4,-.40,.13),(.95,-.32,.18),(1.08,-.32,.3)];tube(pv,.016,M['kabel'])
    ac=[(1.85,-.2,.75),(2.3,-.07,.75),(2.75,-.07,.75)];tube(ac,.014,M['kabel']);box(2.72,2.9,-.10,-.04,.66,.84,M['dark'],.012)
    # Möbel
    st=mat('sto',(.62,.60,.56),.95,bump=.2);box(5.0,7.1,-2.5,-1.75,.18,.48,st,.08);box(5.0,7.1,-1.85,-1.65,.3,.88,st,.08);box(5.35,6.75,-3.2,-2.75,.40,.45,M['holz'],.01)
    for a in(5.42,6.68):box(a-.025,a+.025,-3.0,-2.95,.1,.4,M['steel'])
    for x,y in((9.9,-2.3),(-.2,-2.7)):
        box(x-.28,x+.28,y-.28,y+.28,.1,.62,an,.02);bush(x,y,1.12,.52,M['laub'],7000,.05,(1,1,1.15))
    # Gräser
    for i in range(9):bush(11.9+R.uniform(0,3),R.uniform(-2.4,1),.4,.45,M['laub' if i%3 else 'bluete'],4000,.045)
    # Hochspannungsmast in der Ferne, Holzmast nah
    pol=mat('po',(.20,.14,.09),.9,noise=.4,scale=5,bump=.5);px,py=-6.9,4.5
    tube([(px,py,0),(px,py,6.0)],.11,pol);box(px-.75,px+.75,py-.05,py+.05,5.45,5.57,pol)
    for k in(-.62,0,.62):tube([(px+k,py,5.57),(px+k,py,5.72)],.04,M['steel']);tube(haengen((px+k,py,5.72),(px-34+k,py+30,6.6),1.1),.011,M['kabel'])
    netz=haengen((px+.2,py-.05,5.3),(-1.05,-1.2,3.55),.5);tube(netz,.018,M['kabel']);tube([(-1.05,-1.2,3.5),(-1.05,-1.2,3.75)],.03,M['steel'])
    T=[tree(6,2.2,M['bark'],M['laub'],42000),tree(7,2.6,M['bark'],M['laub2'],42000)]
    place(T[1],(-11.6,7.5,0),1.05,2);place(T[0],(4.5,12.5,0),1.15,4);place(T[1],(9.5,13,0),1.1,1);place(T[0],(16.2,5,0),1,3);hedge(-16,-1.8,10.6,11.6,1.6,M['laub2'],90000);hedge(11.8,20,9,10,1.6,M['laub2'],50000)
    for i in range(46):x=-78+i*3.6+R.uniform(-1.2,1.2);place(T[i%2],(x,R.uniform(46,72),-.3),R.uniform(1.0,1.7),i)
    huegel(M,5)
    if kind!='tag':
        k=1 if kind=='nacht' else .5
        for x in(.2,1.9,4.2,6.4,8.0,10.2):lamp((x,-.9,3.0),11*k,r=.05)
        for i in(1,3,5):lamp((-2.2-i*.95,-2.0,.35),3.5*k,r=.04)
    camera(-3.4,-17,1.75,22,1.2,-.95)
    P=lambda q:[proj(p) for p in q]
    return dict(pv=P(pv),haus=P(ac),netz=P(netz[::3]+[netz[-1]]),akku=P(bat))
