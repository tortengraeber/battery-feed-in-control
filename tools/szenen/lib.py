import bpy, numpy as np, math, json, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
D=bpy.data
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,col,rough=.6,metal=0,noise=0,scale=5,bump=0,bscale=60,spec=.5,emit=None,es=0,trans=0,sub=0,coat=0,col2=None):
    m=D.materials.new(name);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    I=b.inputs;I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Specular IOR Level'].default_value=spec
    I['Transmission Weight'].default_value=trans;I['Coat Weight'].default_value=coat
    if emit:I['Emission Color'].default_value=(*emit,1);I['Emission Strength'].default_value=es
    if noise or col2 or bump:tc=N.new('ShaderNodeTexCoord')
    if noise or col2:
        t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=8;L.new(tc.outputs['Object'],t.inputs['Vector'])
        r=N.new('ShaderNodeValToRGB');c2=col2 or tuple(c*(1-noise) for c in col);r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.65
        r.color_ramp.elements[0].color=(*c2,1);r.color_ramp.elements[1].color=(*col,1);L.new(t.outputs[0],r.inputs[0]);L.new(r.outputs[0],I['Base Color'])
    if bump:
        t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bscale;t.inputs['Detail'].default_value=6;L.new(tc.outputs['Object'],t.inputs['Vector'])
        u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02;L.new(t.outputs[0],u.inputs['Height']);L.new(u.outputs[0],I['Normal'])
    return m
def leafmat(name,c1,c2):
    m=D.materials.new(name);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;N.clear()
    o=N.new('ShaderNodeOutputMaterial');mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=.35;d=N.new('ShaderNodeBsdfDiffuse');t=N.new('ShaderNodeBsdfTranslucent')
    a=N.new('ShaderNodeAttribute');a.attribute_name='var';r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1)
    L.new(a.outputs['Fac'],r.inputs[0]);L.new(r.outputs[0],d.inputs[0]);L.new(r.outputs[0],t.inputs[0]);L.new(d.outputs[0],mx.inputs[1]);L.new(t.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0]);return m
def obj(me,m=None,loc=(0,0,0),rot=(0,0,0)):
    o=D.objects.new(me.name,me);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    if m and not me.materials:me.materials.append(m)
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=0,rot=None):
    c=Vector(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));h=((x1-x0)/2,(y1-y0)/2,(z1-z0)/2)
    v=[(sx*h[0],sy*h[1],sz*h[2]) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=D.meshes.new('b');me.from_pydata(v,[],f);o=obj(me,m,c)
    if rot:o.rotation_euler=rot
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3
        for p in me.polygons:p.use_smooth=True
    return o
def tube(pts,r,m,closed=False):
    c=D.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    s.use_cyclic_u=closed;o=D.objects.new('t',c);bpy.context.scene.collection.objects.link(o);c.materials.append(m);return o
def cut(o,x0,x1,y0,y1,z0,z1):
    k=box(x0,x1,y0,y1,z0,z1,None);k.hide_render=True;k.hide_viewport=False;k.display_type='WIRE'
    b=o.modifiers.new('c','BOOLEAN');b.object=k;b.operation='DIFFERENCE';b.solver='EXACT'
def quads(name,P,m,var=None):
    """P: (n,4,3)"""
    n=len(P);me=D.meshes.new(name);me.vertices.add(n*4);me.vertices.foreach_set('co',P.reshape(-1).astype('f'));me.loops.add(n*4);me.loops.foreach_set('vertex_index',np.arange(n*4,dtype='i'))
    me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype='i'))
    if var is not None:
        a=me.attributes.new('var','FLOAT','FACE');a.data.foreach_set('value',var.astype('f'))
    me.update();me.materials.append(m);return me
R=np.random.default_rng(4)
def leaves(C,size,m,name='l'):
    n=len(C);a=R.normal(size=(n,3));a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(a,R.normal(size=(n,3)));b/=np.linalg.norm(b,axis=1)[:,None]
    s=size*R.uniform(.6,1.3,(n,1));P=np.stack([C-a*s,C+b*s*.45,C+a*s,C-b*s*.45],1);return quads(name,P,m,R.random(n))
def tree(h,rad,bark,leaf,nl=26000,ls=.07):
    pts=[];br=[]
    def go(p,d,l,r,k):
        q=[p]
        for i in range(4):
            d=(d+Vector(R.normal(size=3))*.13+Vector((0,0,.05))).normalized();p=p+d*l/4;q.append(p)
        br.append((q,r))
        if k>=2:pts.extend(q[1:])
        if k<4:
            for i in range(4 if k else 6):
                e=(d*.6+Vector(R.normal(size=3))*.62).normalized();go(q[int(R.integers(2,5))],e,l*.66,r*.55,k+1)
    go(Vector((0,0,0)),Vector((0,0,1)),h*.42,h*.028,0)
    me=D.curves.new('tr','CURVE');me.dimensions='3D';me.bevel_depth=1;me.bevel_resolution=1
    for q,r in br:
        s=me.splines.new('POLY');s.points.add(len(q)-1)
        for i,p in enumerate(q):s.points[i].co=(*p,1);s.points[i].radius=r*(1-.1*i)
    me.materials.append(bark)
    A=np.array([tuple(p) for p in pts]);C=A[R.integers(0,len(A),nl)]+R.normal(size=(nl,3))*rad*.10
    return me,leaves(C,ls,leaf,'tl')
def place(tr,loc,s=1,rz=0):
    for d in tr:
        o=D.objects.new('tree',d);bpy.context.scene.collection.objects.link(o);o.location=loc;o.scale=(s,s,s*R.uniform(.9,1.1));o.rotation_euler=(0,0,rz)
def bush(x,y,z,r,leaf,n=5000,ls=.045,sz=(1,1,1)):
    v=R.normal(size=(n,3));v/=np.linalg.norm(v,axis=1)[:,None];v*=(R.random((n,1))**.25)*r*(1+.18*np.sin(v[:,:1]*9)*np.cos(v[:,2:]*7));v*=np.array(sz);v+=np.array([x,y,z]);obj(leaves(v,ls,leaf,'bu'))
def hedge(x0,x1,y0,y1,h,leaf,n=60000,ls=.06):
    C=R.random((n,3))*[x1-x0,y1-y0,h]+[x0,y0,0];C+=R.normal(size=C.shape)*.05;obj(leaves(C,ls,leaf,'he'));
def grass(x0,x1,y0,y1,n,leaf,h=.085,holes=()):
    y=y0+(y1-y0)*R.random(n)**1.6;x=R.uniform(x0,x1,n);k=np.ones(n,bool)
    for a,b,c,d in holes:k&=~((x>a)&(x<b)&(y>c)&(y<d))
    x,y=x[k],y[k];n=len(x);t=R.uniform(0,6.28,n);hh=h*R.uniform(.5,1.3,n)*(1+.35*np.sin(x*.9)*np.cos(y*.7));w=.006+.0007*np.maximum(0,y-y0)
    dx,dy=np.cos(t)*w,np.sin(t)*w;lx,ly=R.normal(size=(2,n))*.03
    P=np.stack([np.c_[x-dx,y-dy,0*x],np.c_[x+dx,y+dy,0*x],np.c_[x+lx+dx*.2,y+ly+dy*.2,hh],np.c_[x+lx-dx*.2,y+ly-dy*.2,hh]],1);obj(quads('gr',P,leaf,np.clip(R.random(n)*.6+.2+.2*np.sin(x*.5+y*.3),0,1)))
def tiles(x0,x1,ya,za,yb,zb,m,tw=.24,row=.34):
    """Dachfläche von Traufe (ya,za) zum First (yb,zb)"""
    Lg=math.hypot(yb-ya,zb-za);nr=int(Lg/row);nx=int((x1-x0)/tw)*8;X=np.linspace(x0,x1,nx+1);u=np.array([(yb-ya)/Lg,(zb-za)/Lg]);nn=np.array([-u[1],u[0]])*(1 if yb>ya else -1)
    V=[];F=[];wv=np.abs(np.sin((X-x0)/tw*math.pi))**.7*.045
    for r in range(nr):
        for s,ho in((r*Lg/nr,.05),((r+1.08)*Lg/nr,.012)):
            b=len(V)
            for x,w in zip(X,wv):
                p=u*s+nn*(w+ho+0);V.append((x,ya+p[0],za+p[1]))
        a=len(V)-2*(nx+1)
        F+=[(a+i,a+i+1,a+nx+2+i,a+nx+1+i) for i in range(nx)]
        # Stirnseite
        b=len(V)
        for x in X:
            p=u*(r*Lg/nr);V.append((x,ya+p[0],za+p[1]))
        F+=[(b+i,b+i+1,a+i+1,a+i) for i in range(nx)]
    me=D.meshes.new('ti');me.from_pydata(V,[],F);
    return obj(me,m)
def module(cx,y,ztop,w,h,tilt,M,ax='x'):
    """PV-Modul, Oberkante bei (y,ztop), Unterkante nach vorne gekippt"""
    e=D.objects.new('m',None);bpy.context.scene.collection.objects.link(e);e.location=(cx,y,ztop);e.rotation_euler=(-tilt,0,0)
    P=[box(-w/2,w/2,-.035,0,-h,0,M['alu'],.004),box(-w/2+.02,w/2-.02,-.037,-.03,-h+.02,-.02,M['back'])]
    nx=max(2,round(w/.182));nz=max(2,round(h/.182*1)); 
    cw=(w-.05)/nx;ch=(h-.05)/nz
    for i in range(nx):
        for j in range(nz):
            a=-w/2+.025+i*cw;b=-h+.025+j*ch;P.append(box(a+.003,a+cw-.003,-.0385,-.0365,b+.003,b+ch-.003,M['cell']))
    P.append(box(-w/2+.018,w/2-.018,-.0415,-.0395,-h+.018,-.018,M['pvglas']))
    for p in P:p.parent=e
    bpy.context.view_layer.update();return e
def battery(x,y,z,w,d,h,M):
    box(x,x+w,y-d,y,z+.04,z+h,M['bat'],.045);box(x+.05,x+w-.05,y-d+.04,y-.04,z,z+.05,M['dark'])
    box(x+.06,x+w-.06,y-d-.006,y-d+.01,z+h-.30,z+h-.08,M['dark'],.01)
    zs=z+h*.5
    box(x-.002,x+w+.002,y-d-.003,y+.0,zs-.006,zs+.004,M['dark'])
    a,b=x+w*.5-.12,x+w*.5+.12
    box(a-.015,b+.015,y-d-.008,y-d+.01,z+.13,zs-.07,M['dark'],.008)
    return [(a,y-d-.01,z+.145),(b,y-d-.01,z+.145),(b,y-d-.01,zs-.085),(a,y-d-.01,zs-.085)]
def window(wall,x0,x1,z0,z1,y,M,sash=1,sill=True,lit=True,depth=.2):
    if wall:cut(wall,x0,x1,y-.5,y+depth,z0,z1)
    fy=y+depth-.07;f=.065
    for a in((x0,x1,z0,z0+f),(x0,x1,z1-f,z1),(x0,x0+f,z0,z1),(x1-f,x1,z0,z1)):box(a[0],a[1],fy,fy+.06,a[2],a[3],M['frame'],.006)
    for i in range(1,sash):c=x0+(x1-x0)*i/sash;box(c-.05,c+.05,fy-.005,fy+.06,z0,z1,M['frame'],.006)
    box(x0+.02,x1-.02,fy+.03,fy+.035,z0+.02,z1-.02,M['fenster' if lit else 'fensteraus'])
    if sill:box(x0-.05,x1+.05,y-.06,y+depth,z0-.035,z0,M['alu'],.005)
def world(kind,rot,clouds=.5):
    s=bpy.context.scene;w=D.worlds.new('w');s.world=w;w.use_nodes=True;nt=w.node_tree;N=nt.nodes;L=nt.links;bg=next(n for n in N if n.type=='BACKGROUND')
    sk=N.new('ShaderNodeTexSky');el={'tag':38,'abend':3.2,'nacht':-0}[kind]
    if kind=='tag':
        ty=[i.identifier for i in sk.bl_rna.properties['sky_type'].enum_items];sk.sky_type=next(t for t in('MULTIPLE_SCATTERING','NISHITA','SINGLE_SCATTERING') if t in ty)
        sk.sun_elevation=math.radians(el);sk.sun_rotation=math.radians(rot);sk.sun_disc=kind=='tag';sk.sun_intensity=.55 if kind=='tag' else 1
    tc=N.new('ShaderNodeTexCoord');sep=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],sep.inputs[0])
    add=N.new('ShaderNodeMath');add.operation='ADD';add.inputs[1].default_value=.12;L.new(sep.outputs[2],add.inputs[0])
    comb=N.new('ShaderNodeCombineXYZ')
    for k in(0,1):
        dv=N.new('ShaderNodeMath');dv.operation='DIVIDE';L.new(sep.outputs[k],dv.inputs[0]);L.new(add.outputs[0],dv.inputs[1]);L.new(dv.outputs[0],comb.inputs[k])
    n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.62;n.inputs['Detail'].default_value=12;n.inputs['Roughness'].default_value=.58;n.inputs['Distortion'].default_value=.25;L.new(comb.outputs[0],n.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=1-clouds;r.color_ramp.elements[1].position=1-clouds+.22;r.color_ramp.elements[1].color=(.85,.85,.85,1);r.color_ramp.elements[0].color=(0,0,0,1);L.new(n.outputs[0],r.inputs[0])
    # am Horizont ausblenden
    hz=N.new('ShaderNodeMapRange');hz.inputs[1].default_value=.02;hz.inputs[2].default_value=.16;L.new(sep.outputs[2],hz.inputs[0])
    mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(r.outputs[0],mu.inputs[0]);L.new(hz.outputs[0],mu.inputs[1])
    mix=N.new('ShaderNodeMix');mix.data_type='RGBA';L.new(mu.outputs[0],mix.inputs[0]);ca=[i for i in mix.inputs if i.type=='RGBA'];out=[o for o in mix.outputs if o.type=='RGBA'][0]
    if kind=='abend':
        g=N.new('ShaderNodeValToRGB');e=g.color_ramp.elements;e[0].color=(1.0,.36,.12,1);e[1].position=.75;e[1].color=(.045,.085,.24,1)
        for p,c in((.07,(.95,.40,.20)),(.17,(.62,.33,.32)),(.32,(.25,.22,.38))):q=e.new(p);q.color=(*c,1)
        L.new(sep.outputs[2],g.inputs[0]);L.new(g.outputs[0],ca[0]);ca[1].default_value=(.95,.36,.24,1);bg.inputs[1].default_value=.62
    elif kind=='nacht':
        g=N.new('ShaderNodeValToRGB');g.color_ramp.elements[0].color=(.030,.050,.105,1);g.color_ramp.elements[1].color=(.004,.009,.028,1);g.color_ramp.elements[1].position=.55;L.new(sep.outputs[2],g.inputs[0])
        st=N.new('ShaderNodeTexVoronoi');st.inputs['Scale'].default_value=190;L.new(tc.outputs['Generated'],st.inputs['Vector']);sr=N.new('ShaderNodeValToRGB');sr.color_ramp.elements[0].color=(1.2,1.25,1.4,1);sr.color_ramp.elements[1].color=(0,0,0,1);sr.color_ramp.elements[1].position=.07;L.new(st.outputs['Distance'],sr.inputs[0])
        ad=N.new('ShaderNodeMix');ad.data_type='RGBA';ad.blend_type='ADD';ad.inputs[0].default_value=.6;q=[i for i in ad.inputs if i.type=='RGBA'];L.new(g.outputs[0],q[0]);L.new(sr.outputs[0],q[1]);L.new([o for o in ad.outputs if o.type=='RGBA'][0],ca[0]);ca[1].default_value=(.030,.040,.070,1)
        bg.inputs[1].default_value=1.0
    else:
        L.new(sk.outputs[0],ca[0]);ca[1].default_value={'tag':(8.4,8.7,9.2,1),'abend':(3.0,1.15,.75,1)}[kind];bg.inputs[1].default_value={'tag':.13,'abend':.34}[kind]
    L.new(out,bg.inputs[0])
    if kind=='abend':
        l=D.lights.new('so','SUN');l.energy=.9;l.color=(1,.46,.20);l.angle=.03;o=D.objects.new('so',l);s.collection.objects.link(o);o.rotation_euler=(math.radians(78),0,math.radians(-48))
    if kind=='nacht':
        l=D.lights.new('mond','SUN');l.energy=.22;l.color=(.62,.74,1);l.angle=.02;o=D.objects.new('mond',l);s.collection.objects.link(o);o.rotation_euler=(math.radians(50),0,math.radians(-35))
def lamp(p,e,c=(1,.68,.36),r=.08):
    l=D.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=r;o=D.objects.new('l',l);bpy.context.scene.collection.objects.link(o);o.location=p
def camera(x,y,z,breite,mitte_x,unten_z,W=1800,H=600):
    s=bpy.context.scene;c=D.cameras.new('c');o=D.objects.new('c',c);s.collection.objects.link(o);s.camera=o;d=-y
    o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,0);c.sensor_width=36;c.lens=36*d/breite;h=breite*H/W;c.shift_x=(mitte_x-x)/breite;c.shift_y=(unten_z+h/2-z)/breite;c.clip_end=3000;return o
def render(path,scale=100,spp=96,W=1800,H=600,exp=0):
    s=bpy.context.scene;r=s.render;r.engine='CYCLES';cy=s.cycles;cy.device='CPU';cy.samples=spp;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.use_denoising=True;cy.max_bounces=6;cy.sample_clamp_indirect=4;cy.caustics_reflective=False;cy.caustics_refractive=False
    r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=scale;r.image_settings.file_format='PNG';r.filepath=path;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=exp;r.use_persistent_data=True
    bpy.ops.render.render(write_still=True)
def proj(p):
    s=bpy.context.scene;s.render.resolution_x=1800;s.render.resolution_y=600;bpy.context.view_layer.update();v=w2c(s,s.camera,Vector(p));return [round(v.x*1800,1),round((1-v.y)*600,1)]
def standard(kind):
    n=kind=='nacht';a=kind=='abend'
    M=dict(alu=mat('alu',(.62,.64,.66),.35,.9),back=mat('back',(.012,.014,.02),.5),cell=mat('cell',(.006,.010,.030),.28,.2),dark=mat('dark',(.02,.022,.025),.4),bat=mat('bat',(.72,.73,.74),.38,.1),
    pvglas=mat('pvglas',(1,1,1),.04,trans=1),frame=mat('frame',(.80,.80,.79),.4),frame_d=mat('frd',(.05,.055,.06),.4),
    fenster=mat('fe',(.015,.02,.025),.03,spec=.9,emit=(1,.60,.27),es=1.0),fensteraus=mat('fa',(.015,.02,.025),.03,spec=.9),
    steel=mat('steel',(.25,.26,.28),.4,.8),kabel=mat('kabel',(.02,.02,.02),.5),bark=mat('bark',(.16,.11,.075),.9,noise=.5,scale=9,bump=.8,bscale=14),
    putz=mat('putz',(.80,.76,.68),.9,noise=.07,scale=.8,bump=.25,bscale=130),stein=mat('stein',(.42,.40,.37),.85,noise=.3,scale=3,bump=.4,bscale=40),beton=mat('beton',(.45,.45,.44),.85,noise=.18,scale=2,bump=.2,bscale=50),
    erde=mat('erde',(.05,.085,.022),1,noise=.4,scale=.35),holz=mat('holz',(.30,.17,.085),.6,noise=.45,scale=4,bump=.2),gras=leafmat('gras',(.045,.10,.014),(.15,.24,.04)),
    laub=leafmat('laub',(.03,.075,.012),(.12,.20,.035)),laub2=leafmat('laub2',(.02,.055,.015),(.075,.14,.035)),bluete=leafmat('bl',(.55,.10,.22),(.85,.35,.45)))
    # Fensterlicht: warm, mit Vorhangfalten und Helligkeitsverlauf
    m=M['fenster'];nt=m.node_tree;N=nt.nodes;L=nt.links;b=next(q for q in N if q.type=='BSDF_PRINCIPLED');st={'tag':0,'abend':1.0,'nacht':.62}[kind]
    b.inputs['Emission Strength'].default_value=0
    if st:
        tc=N.new('ShaderNodeTexCoord');wv=N.new('ShaderNodeTexWave');wv.inputs['Scale'].default_value=5;wv.inputs['Distortion'].default_value=1.5;wv.bands_direction='X';L.new(tc.outputs['Object'],wv.inputs[0])
        no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.7;L.new(tc.outputs['Object'],no.inputs['Vector']);mm=N.new('ShaderNodeMath');mm.operation='MULTIPLY_ADD';mm.inputs[1].default_value=.35;L.new(wv.outputs[1],mm.inputs[0]);L.new(no.outputs[0],mm.inputs[2])
        ra=N.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].position=.3;ra.color_ramp.elements[0].color=(.16,.055,.015,1);ra.color_ramp.elements[1].position=.9;ra.color_ramp.elements[1].color=(1,.47,.14,1);L.new(mm.outputs[0],ra.inputs[0]);L.new(ra.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=st
    # Glas ohne Rauschen: dünn und klar
    m=M['pvglas'];nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');x=nt.nodes.new('ShaderNodeMixShader');t=nt.nodes.new('ShaderNodeBsdfTransparent');g=nt.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.03;f=nt.nodes.new('ShaderNodeFresnel');f.inputs[0].default_value=1.4
    nt.links.new(f.outputs[0],x.inputs[0]);nt.links.new(t.outputs[0],x.inputs[1]);nt.links.new(g.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0]);return M
def huegel(M,seed=0,y0=90,amp=5):
    g=np.random.default_rng(seed+3)
    for k,(y,a,c,ro) in enumerate(((y0+90,amp,(.13,.20,.10),.4),(y0+330,amp*3.2,(.20,.27,.24),.3),(y0+900,amp*11,(.33,.42,.50),.15))):
        X=np.linspace(-1600,1600,900);Z=sum(np.sin(X/(260/2**q*(1+k))+g.uniform(0,6))/1.75**q for q in range(8));Z=a*(1.1+.42*Z)
        V=[(x,y,-4) for x in X]+[(x,y+30,max(.5,z)) for x,z in zip(X,Z)];n=len(X);me=D.meshes.new('h');me.from_pydata(V,[],[(i,i+1,n+i+1,n+i) for i in range(n-1)]);obj(me,mat('hu%d'%k,c,1,noise=ro,scale=.03))
def haengen(a,b,s,n=24):
    a,b=np.array(a),np.array(b);return [tuple(a+(b-a)*t-np.array([0,0,4*s*t*(1-t)])) for t in np.linspace(0,1,n)]
