from lib import *
def balkon(x0,x1,z,M,module_=False,by=-1.7):
    box(x0,x1,by,0,z-.2,z,M['beton'],.015);box(x0+.0,x1-.0,by-.012,by,z-.2,z,M['alu'])
    ho=z+1.05
    tube([(x0+.03,0,ho),(x0+.03,by+.03,ho),(x1-.03,by+.03,ho),(x1-.03,0,ho)],.024,M['steel'])
    n=int((x1-x0)/1.2)
    for i in range(n+1):x=x0+.03+(x1-x0-.06)*i/n;box(x-.018,x+.018,by+.012,by+.048,z,ho,M['steel'])
    for i in range(n):a=x0+.03+(x1-x0-.06)*i/n;b=x0+.03+(x1-x0-.06)*(i+1)/n;box(a+.03,b-.03,by+.026,by+.034,z+.06,ho-.05,M['glasb'])
    for x in(x0+.03,x1-.03):box(x-.004,x+.004,by+.06,-.03,z+.06,ho-.05,M['glasb'])
def fassade(x0,x1,y,h,putz,M,g0=0,gz=3.0,fx=2.6,lit=.4,T=12):
    w=box(x0,x1,y,y+T,0,h,putz);n=int((x1-x0)/fx)
    for g in range(g0,int(h/gz)):
        for i in range(n):
            a=x0+(x1-x0)*(i+.5)/n;z=g*gz+.95
            q=1.25;box(a-q/2-.05,a+q/2+.05,y-.03,y+.02,z-.05,z+1.55,M['frame']);box(a-q/2,a-.03,y-.045,y-.03,z,z+1.5,M['fenster' if R.random()<lit else 'fensteraus']);box(a+.03,a+q/2,y-.045,y-.03,z,z+1.5,M['fenster' if R.random()<lit else 'fensteraus'])
            box(a-q/2-.1,a+q/2+.1,y-.12,y,z-.1,z-.05,M['beton'])
    return w
def build(kind):
    reset();M=standard(kind);M['glasb']=mat('gb',(.75,.85,.84),.08,trans=0,spec=.6)
    m=M['glasb'];nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');x=nt.nodes.new('ShaderNodeMixShader');t=nt.nodes.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.80,.88,.87,1);g=nt.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.05;x.inputs[0].default_value=.10
    nt.links.new(t.outputs[0],x.inputs[1]);nt.links.new(g.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0])
    pw=mat('pw',(.78,.77,.74),.9,noise=.06,scale=.7,bump=.2,bscale=130);an=mat('an',(.115,.125,.135),.8,noise=.15,scale=1.5,bump=.2,bscale=120)
    # eigenes Haus: drei Geschosse sichtbar
    w=box(0,22,0,12,0,16,pw);box(5.95,22,-.03,0,0,16,an);box(-.012,22,-.012,0,0,.5,M['beton'])
    G=3.0
    for g in range(0,4):
        z=g*G+.12
        for a,b in((.75,2.85),(3.15,5.2)):
            if g==0:window(w,a+.2,b-.2,1.0,2.35,0,dict(M,frame=M['frame_d']),2,lit=g!=0)
            else:window(w,a,b,z,z+2.25,0,dict(M,frame=M['frame_d']),2,False,lit=not(g==2 and a<1))
        window(None,6.7,7.9,z+.9,z+2.2,-.25,dict(M,frame=M['frame_d']),1,lit=g%2==1);window(None,9.4,11.4,z+.0,z+2.2,-.25,dict(M,frame=M['frame_d']),2,False,lit=g==2)
    for g in(1,2,3):balkon(.25,5.75,g*G+.1,M);balkon(8.9,14,g*G+.1,M)
    Z=G+.1
    # Module am Balkon im 1. Stock
    for cx in(2.98,4.78):module(cx,-1.70,Z+1.13,1.76,1.13,.20,M)
    bat=battery(.62,-.75,Z,.72,.36,1.0,M)
    tube([(2.16,-1.80,Z+.12),(2.05,-1.55,Z+.03),(1.36,-.95,Z+.03),(1.33,-.95,Z+.28)],.014,M['kabel'])
    kz=Z+.62;tube([(1.0,-.73,kz),(1.0,-.05,kz),(.42,-.03,kz)],.014,M['kabel']);box(.34,.5,-.05,0,kz-.08,kz+.08,M['frame'],.012)
    # Pflanzen auf Balkonen
    for x,g in((5.3,2),(.7,2),(1.2,3),(5.2,3),(9.4,1),(13.2,2)):
        z=g*G+.1;box(x-.18,x+.18,-1.45,-1.09,z,z+.34,mat('tp',(.33,.12,.06),.8),.03);bush(x,-1.27,z+.62,.38,M['laub'],3500,.045)
    for x in np.arange(9.2,13.8,.5):bush(x,-1.82,2*G+.95,.26,M['bluete' if int(x*2)%2 else 'laub'],900,.035)
    # Straße
    asp=mat('as',(.055,.056,.06),.85,noise=.3,scale=2,bump=.3,bscale=80);box(-300,300,-60,300,-1,-.12,asp);box(-300,300,-3.4,.2,-.12,0,M['stein'],.02);box(-300,300,-3.55,-3.4,-.12,.015,M['beton'],.02)
    pf=[mat('p%d'%i,c,.9,noise=.12,scale=.6,bump=.15,bscale=90) for i,c in enumerate(((.62,.46,.30),(.55,.56,.55),(.66,.58,.42),(.46,.27,.20),(.60,.62,.60)))]
    L={'tag':0,'abend':.42,'nacht':.38}[kind]
    # Gegenüber und Straßenflucht links
    x=-3.8
    for i,(b,h) in enumerate(((9,10.2),(10,13.0),(8,9.3),(11,12.4),(9,14),(10,10),(12,13))):
        x-=b;y=44+i*1.4;fassade(x,x+b,y,h,pf[i%5],M,lit=L);
        dm=mat('dm%d'%i,(.16+.05*(i%3),.075,.05),.8,noise=.3,scale=2);tiles(x-.1,x+b+.1,y-.4,h-.1,y+5,h+3.0,dm,tw=.3,row=.4)
        for k in range(int(b/3.4)):q=x+1.7+k*3.4;box(q-.6,q+.6,y+1.0,y+3,h+.6,h+2.0,pf[i%5]);box(q-.42,q+.42,y+.97,y+1.0,h+.85,h+1.8,M['fenster' if R.random()<L else 'fensteraus'])
    for i,(a,b,y,h) in enumerate(((-14,4,86,20),(-46,-28,96,27),(-84,-60,105,24),(-120,-95,100,31))):fassade(a,b,y,h,pf[(i+2)%5],M,lit=L)
    T=[tree(4.6,1.8,M['bark'],M['laub'],36000,.075),tree(5,1.9,M['bark'],M['laub2'],36000,.075)]
    for i,(x,y) in enumerate(((-9.5,9),(-14,22),(-20,14),(-4.5,26),(-31,24),(-10,33),(-24,34))):place(T[i%2],(x,y,0),1.0,i*1.3)
    # Laternen, Verteilerkasten
    for x,y in((-5.4,5.5),(-12.5,7),(-20,8.5)):
        tube([(x,y,0),(x,y,5.2),(x+.25,y,5.5),(x+.9,y,5.55)],.05,M['steel']);lm=mat('la%d'%int(-x),(.9,.85,.7),.4,emit=(1,.72,.4),es=0 if kind=='tag' else 25);box(x+.75,x+1.25,y-.1,y+.1,5.47,5.52,lm)
        if kind!='tag':lamp((x+1,y,5.3),160 if kind=='nacht' else 90,r=.12)
    kx=-4.6;gr=mat('gr2',(.36,.40,.37),.6,noise=.1);box(kx-.45,kx+.45,-1.0,-.62,0,1.15,gr,.02);box(kx-.5,kx+.5,-1.04,-.58,1.13,1.19,M['beton'],.01);box(kx-.006,kx+.006,-1.006,-.99,.12,1.1,M['dark'])
    tube([(-.02,-.06,.1),(-.02,-.06,Z+.5)],.03,M['steel'])
    netz=[(kx+.45,-1.02,.35),(kx+.8,-1.0,.06),(-.9,-.6,.03),(-.08,-.08,.05),(-.05,-.1,1.4),(-.05,-.1,Z+.62),(.34,-.06,kz)];tube(netz,.016,M['kabel'])
    if kind!='tag':
        k=1 if kind=='nacht' else .6
        for g in(1,2,3):lamp((3,-.4,g*G+2.6),16*k);lamp((11,-.4,g*G+2.6),10*k)
    camera(-4.0,-16,3.3,20,1.3,-.2)
    P=lambda q:[proj(p) for p in q]
    return dict(pv=P([(2.16,-1.80,Z+.12),(2.05,-1.55,Z+.03),(1.36,-.95,Z+.03),(1.33,-.95,Z+.28)]),haus=P([(1.0,-.73,kz),(1.0,-.05,kz),(.42,-.03,kz)]),netz=P(netz),akku=P(bat))
