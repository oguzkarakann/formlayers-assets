# args: MODE hang|settle|flip|stone, VAL (settle: 0..1 time, flip: degrees)
MODE=argv[4] if len(argv)>4 else "hang"; VAL=float(argv[5]) if len(argv)>5 else 0.
import numpy as np
copper = mat("copper", hexc("#A4643C"), 1., .26, 0.)
steel = mat("steel", hexc("#B4AFA8"), 1., .24, 0.)
stone = mat("stone", hexc("#EFE6D9"), 0., .8, 0., ("stone",14,.4))
arch = mat("arch", hexc("#EADFCC"), 0., .72, 0., ("stone",22,.55))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
wal = mat("walnut", hexc("#6B452C"), 0., .42, 0., None, .15)
nt=wal.node_tree; p=nt.nodes["Principled BSDF"]
tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.1,14,14)
t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=1.6; t.inputs["Detail"].default_value=9; t.inputs["Distortion"].default_value=.7
cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.32; cr.color_ramp.elements[1].position=.7
cr.color_ramp.elements[0].color=hexc("#43291A"); cr.color_ramp.elements[1].color=hexc("#8A5E3E")
b=nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.12; b.inputs["Distance"].default_value=.01
nt.links.new(tc.outputs["Object"],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs["Vector"]); nt.links.new(t.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs["Base Color"]); nt.links.new(t.outputs[0],b.inputs["Height"]); nt.links.new(b.outputs[0],p.inputs["Normal"])
import bmesh
def add(o,m): o.data.materials.append(m); return o
def bev(o,w_=.012,s=4):
    md=o.modifiers.new("b","BEVEL"); md.width=w_; md.segments=s; md.limit_method='ANGLE'; md.angle_limit=math.radians(40)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(42)); return o
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,12,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
PC=1.3; BT=.15; TOP=2*PC; ZB=TOP-BT       # flip centre height, board thickness, board top / underside
root=bpy.data.objects.new("root",None); root.location=(0,0,PC); sc.collection.objects.link(root)
parts=[]
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,TOP-BT/2)); bd=bpy.context.object; bd.scale=(2.6,1.5,BT); bpy.ops.object.transform_apply(scale=True); add(bd,wal); bev(bd,.022,5); parts.append(bd)
PIT=.058; WR=.0078
# rows: (y, half span, number of links)
ROWS=[(-.54,1.08,62),(-.18,1.08,74),(.18,1.08,74),(.54,1.08,62),(-.36,.52,34),(0.,.52,38),(.36,.52,34)]
def loads(n):
    m=np.full(n+1,.10); k=9 if n>50 else 5
    ix=[round(n*(i+1)/(k+1)) for i in range(k)]
    m[ix]+=1.0; return m,ix
def rest(hs,n):  # static shape of a weighted chain: constant horizontal tension, shoot on H
    m,ix=loads(n); V=np.cumsum(m[1:-1]); V=np.concatenate([[0],V]); V=V-V[-1]/2   # vertical force per link
    lo,hi=1e-4,1e4
    for _ in range(200):
        H_=math.sqrt(lo*hi); c=H_/np.hypot(H_,V)
        if PIT*c.sum()>2*hs: hi=H_
        else: lo=H_
    T=np.hypot(H_,V); dx=PIT*H_/T; dz=PIT*V/T
    x=np.concatenate([[0],np.cumsum(dx)])-hs; z=np.concatenate([[0],np.cumsum(dz)]); return x,z,ix
def settle(hs,n,tau,seed):  # PBD drop from a loose zig-zag under the board, eased into the static shape
    xr,zr,ix=rest(hs,n)
    if tau>=1: return xr,zr,np.zeros(n+1),ix
    m,_=loads(n); wi=1/m; wi[0]=wi[-1]=0
    rng=np.random.default_rng(seed); s=np.linspace(0,1,n+1)
    P=np.stack([np.linspace(-hs,hs,n+1),-.30*np.sin(np.pi*s)*(1+.6*np.sin(5*np.pi*s+seed))],1)
    Q=P.copy(); dt=1/240
    for k in range(int(tau*.95/dt)):
        v=(P-Q)*.994; Q=P.copy(); P=P+v; P[1:-1,1]-=9.8*dt*dt*.8; P[0]=(-hs,0); P[-1]=(hs,0)
        for _ in range(60):
            for o in (0,1):
                a=np.arange(o,n,2); d=P[a+1]-P[a]; L=np.hypot(d[:,0],d[:,1])+1e-9; ws=wi[a]+wi[a+1]
                c=((L-PIT)/L/ws)[:,None]*d; c=np.where((L>PIT)[:,None],c,.15*c); P[a]+=c*wi[a][:,None]; P[a+1]-=c*wi[a+1][:,None]
    f=tau**4; x=P[:,0]*(1-f)+xr*f; z=P[:,1]*(1-f)+zr*f
    sw=.16*(1-tau)*np.sin(np.pi*s)*math.cos(6*tau+seed); return x,z,sw,ix
def linkmesh():
    a=PIT/2+WR*1.0; r=.0165; hl=a-r+.002; path=[]
    for i in range(25): an=-math.pi/2+math.pi*i/24; path.append((hl+r*math.cos(an),r*math.sin(an),an))
    for i in range(25): an=math.pi/2+math.pi*i/24; path.append((-hl+r*math.cos(an),r*math.sin(an),an))
    V=[];F=[];N=len(path);K=16
    for (x,y,an) in path:
        for k in range(K):
            q=2*math.pi*k/K; e=WR*math.cos(q); V.append((x+e*math.cos(an),y+e*math.sin(an),WR*math.sin(q)))
    for i in range(N):
        for k in range(K): F.append((i*K+k,((i+1)%N)*K+k,((i+1)%N)*K+(k+1)%K,i*K+(k+1)%K))
    me=bpy.data.meshes.new("link"); me.from_pydata(V,[],F); me.materials.append(steel); me.polygons.foreach_set("use_smooth",[True]*len(F)); me.update(); return me
from mathutils import Matrix
def lathe(name,prof,m,K=64):
    V=[(r*math.cos(2*math.pi*k/K),r*math.sin(2*math.pi*k/K),z) for r,z in prof for k in range(K)]
    F=[(i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k) for i in range(len(prof)-1) for k in range(K)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(m); me.polygons.foreach_set("use_smooth",[True]*len(F)); me.update(); return me
if MODE!="stone":
    lk=linkmesh()
    # plumb-bob: rounded shoulder, slender taper, turned tip
    pr=[(.0001,0)]+[(.034*math.sin(q),-.034*.55*(1-math.cos(q))) for q in np.linspace(.1,math.pi/2,12)]
    pr+=[(.034,-.019-.045*k/3) for k in range(1,4)]+[(.034-.030*(k/10)**1.35,-.064-.058*k/10) for k in range(1,11)]+[(.0001,-.1235)]
    bob=lathe("bob",pr[::-1],copper); wire=lathe("wire",[(.0035,-.05),(.0035,.004)],steel,16)
    for ri_,(y,hs,n) in enumerate(ROWS):
        x,z,sw,ix=settle(hs,n,VAL if MODE=="settle" else 1.,ri_)
        P=np.stack([x,y+sw,ZB-.045+z],1)
        for i in range(n):
            a,b_=Vector(P[i]),Vector(P[i+1]); X=(b_-a).normalized(); Y=Vector((0,1,0)); Z=X.cross(Y).normalized(); Y=Z.cross(X)
            if i%2: Y,Z=Z,-Y
            o=bpy.data.objects.new("l",lk); o.matrix_world=Matrix.Translation((a+b_)/2)@Matrix((X,Y,Z)).transposed().to_4x4(); sc.collection.objects.link(o); parts.append(o)
        for i in ix:
            for me_,dz in ((wire,-.012),(bob,-.058)):
                o=bpy.data.objects.new("w",me_); o.location=(P[i][0],P[i][1],P[i][2]+dz); sc.collection.objects.link(o); parts.append(o)
        for sx in (-1,1):   # screw eyes in the board
            bpy.ops.mesh.primitive_torus_add(major_radius=.022,minor_radius=.0075,major_segments=40,minor_segments=14,location=(sx*hs,y,ZB-.030),rotation=(math.pi/2,0,0)); o=add(bpy.context.object,copper); bpy.ops.object.shade_smooth(); parts.append(o)
            bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.03,depth=.008,location=(sx*hs,y,ZB-.004)); o=add(bpy.context.object,copper); bpy.ops.object.shade_smooth_by_angle(angle=.6); parts.append(o)
    if MODE in("hang","settle"):
        for sx in (-1.12,1.12):
            for sy in (-.58,.58):
                bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.011,depth=6,location=(sx,sy,TOP+3)); add(bpy.context.object,steel); bpy.ops.object.shade_smooth()
                bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.045,depth=.05,location=(sx,sy,TOP+.025)); bev(add(bpy.context.object,copper),.01,4)
else:
    # same curves, built as voussoirs (modelled hanging, flipped with the board)
    for y,hs,n in ROWS:
        x,z,ix=rest(hs,n); x=np.concatenate([[x[0]],x[1:-1],[x[-1]]])
        s=np.linspace(0,1,n+1); q=np.linspace(0,1,401); X=np.interp(q,s,x); Z=np.interp(q,s,z)
        ker=np.hanning(61); ker/=ker.sum()
        def smooth(A): e=np.concatenate([2*A[0]-A[30:0:-1],A,2*A[-1]-A[-2:-32:-1]]); return np.convolve(e,ker,'valid')
        X,Z=smooth(X),smooth(Z); Z[0]=Z[-1]=0
        big=n>50; th=.062 if big else .045; wd=.075 if big else .055; k=27 if big else 15; gap=.0035
        al=np.concatenate([[0],np.cumsum(np.hypot(np.diff(X),np.diff(Z)))]); al/=al[-1]; ln=PIT*n
        def at(u):
            px,pz=np.interp(u,al,X),np.interp(u,al,Z); e=.012; a,b_=max(0,u-e),min(1,u+e)
            tx,tz=np.interp(b_,al,X)-np.interp(a,al,X),np.interp(b_,al,Z)-np.interp(a,al,Z); L=math.hypot(tx,tz); return px,pz,-tz/L,tx/L
        for i in range(k):
            u0,u1=i/k+gap/ln,(i+1)/k-gap/ln; V=[]; S=6
            for j in range(S+1):
                px,pz,nx,nz=at(u0+(u1-u0)*j/S)
                for sn,sy in ((1,-1),(1,1),(-1,1),(-1,-1)): V.append((px+sn*nx*th,y+sy*wd,ZB+pz+sn*nz*th))
            F=[(3,2,1,0),(S*4,S*4+1,S*4+2,S*4+3)]
            for j in range(S):
                for c in range(4): F.append((j*4+c,j*4+(c+1)%4,j*4+4+(c+1)%4,j*4+4+c))
            me=bpy.data.meshes.new("v"); me.from_pydata(V,[],F); me.update(); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
            o=bpy.data.objects.new("v",me); sc.collection.objects.link(o); add(o,copper if i==k//2 else arch); bev(o,.006,3); parts.append(o)
bpy.context.view_layer.update()
for o in parts:
    mw=o.matrix_world.copy(); o.parent=root; o.matrix_parent_inverse=root.matrix_world.inverted(); o.matrix_world=mw
root.rotation_euler=(0,math.radians(180 if MODE=="stone" else VAL if MODE=="flip" else 0),0)
if MODE in("flip","stone"): root.location.z+=.002
