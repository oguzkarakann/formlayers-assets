# args: ANG bend angle deg, LIFT punch lift, MODE press|part
ANG=float(argv[4]) if len(argv)>4 else 90.; LIFT=float(argv[5]) if len(argv)>5 else 0.; MODE=argv[6] if len(argv)>6 else "press"
import bmesh
from shapely.geometry import Polygon, Point, box as sbox
copper = mat("copper", hexc("#A4643C"), 1., .25, 0.)
stone = mat("stone", hexc("#EFE6D9"), 0., .8, 0., ("stone",14,.4))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def brushed(name,col,rough,scale,strength):
    m=mat(name,hexc(col),1.,rough); nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=scale
    t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=1; t.inputs["Detail"].default_value=6
    b=nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=strength; b.inputs["Distance"].default_value=.01
    nt.links.new(tc.outputs["Object"],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs["Vector"]); nt.links.new(t.outputs[0],b.inputs["Height"]); nt.links.new(b.outputs[0],p.inputs["Normal"]); return m
alu=brushed("alu","#D4D0CA",.33,(150,2.5,150),.16)   # grain runs along the bend line
edge=brushed("edge","#C2BDB6",.42,(60,60,60),.08)
die=brushed("die","#5E534B",.36,(120,2,120),.12)
def add(o,m): o.data.materials.append(m); return o
def smooth(o,w_=0,s=3,lim=40):
    if w_: md=o.modifiers.new("b","BEVEL"); md.width=w_; md.segments=s; md.limit_method='ANGLE'; md.angle_limit=math.radians(lim)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32)); return o
bpy.ops.mesh.primitive_plane_add(size=60); gnd=add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,12,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
T=.12; RI=.12; A=.46; RS=.06; LL,LR=.84,1.30; YW=.80; DH=1.05       # sheet, inside radius, V half opening, shoulder radius, flat lengths, half width, die height
SX=A+RS/math.tan(math.radians(66.25))
h=math.radians(ANG)/2; ZC=(RI+T+RS-SX*math.sin(h))/math.cos(h)-RS
BA=2*h*(RI+.44*T)
def fromsec(name,poly,y0,y1,m,w_=.012):   # xz section extruded along y
    me=bpy.data.meshes.new(name); bm=bmesh.new(); c=list(poly.exterior.coords)[:-1]
    a=[bm.verts.new((x,y0,z)) for x,z in c]; b=[bm.verts.new((x,y1,z)) for x,z in c]
    for k in range(len(c)): bm.faces.new((a[k],a[(k+1)%len(c)],b[(k+1)%len(c)],b[k]))
    bm.faces.new(a); bm.faces.new(b); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m); return smooth(o,w_)
def leg(bm,L,sgn,holes):
    # flat leg in (d along leg, y, w through thickness: 0 = inside face, T = outside face); seam at d=0 left open
    po=sbox(-.3,-YW,L,YW).buffer(-.10).buffer(.10,quad_segs=12).intersection(sbox(0,-YW,L,YW))
    for (d,y,r) in holes: po=po.difference(Point(d,y).buffer(r,quad_segs=24))
    u=Vector((sgn*math.cos(h),0,math.sin(h))); nrm=Vector((sgn*math.sin(h),0,-math.cos(h))); C=Vector((0,0,ZC))
    loops=[list(po.exterior.coords)[:-1]]+[list(q.coords)[:-1] for q in po.interiors]; lay=[]
    for w_ in (0,T): lay.append([[bm.verts.new(C+nrm*(RI+w_)+u*d+Vector((0,y,0))) for d,y in lp] for lp in loops])
    for j,lp in enumerate(loops):
        for k in range(len(lp)):
            k2=(k+1)%len(lp)
            if j==0 and abs(lp[k][0])<1e-6 and abs(lp[k2][0])<1e-6: continue
            f=bm.faces.new((lay[0][j][k],lay[0][j][k2],lay[1][j][k2],lay[1][j][k])); f.material_index=1
    for g in lay:
        ed=[bm.edges.get((l[k],l[(k+1)%len(l)])) or bm.edges.new((l[k],l[(k+1)%len(l)])) for l in g for k in range(len(l))]
        bmesh.ops.triangle_fill(bm,use_beauty=True,edges=ed)
def sheet():
    me=bpy.data.meshes.new("sheet"); bm=bmesh.new()
    leg(bm,LL-BA/2,-1,[(.44,-.48,.085),(.44,.48,.085)]); leg(bm,LR-BA/2,1,[(.78,-.48,.085),(.78,.48,.085),(.78,0,.17)])
    if h>1e-4:
        N=max(4,int(ANG/2.5)); rows=[]
        for i in range(N+1):
            q=-h+2*h*i/N; rows.append([bm.verts.new((r*math.sin(q),y,ZC-r*math.cos(q))) for r,y in ((RI,-YW),(RI,YW),(RI+T,YW),(RI+T,-YW))])
        for a,b in zip(rows,rows[1:]):
            for c in range(4): f=bm.faces.new((a[c],a[(c+1)%4],b[(c+1)%4],b[c])); f.material_index=c%2
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); print("open edges",sum(1 for e in bm.edges if not e.is_manifold))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("sheet",me); sc.collection.objects.link(o); add(o,alu); add(o,edge); return smooth(o,.007,3,50)
sh=sheet()
if MODE=="press":
    v=math.tan(math.radians(42.5)); d=sbox(-.92,-DH,.92,0).difference(Polygon([(-A-.2*v,.2),(A+.2*v,.2),(0,-A/v)])).difference(sbox(-.035,-A/v-.10,.035,-.3))
    d=d.buffer(-RS,quad_segs=16).buffer(RS,quad_segs=16); do=fromsec("die",d,-1.0,1.0,die,.012); do.location.z=DH
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.09)); 
    ft=bpy.context.object; ft.scale=(2.5,2.3,.18); bpy.ops.object.transform_apply(scale=True); add(ft,die); smooth(ft,.02,4)
    r=RI*.985; pp=[(r*math.sin(q),-r*math.cos(q)) for q in [math.radians(-50+100*i/40) for i in range(41)]]
    e=pp[-1]; k=(.30-e[0])/math.sin(math.radians(40)); zz=e[1]+k*math.cos(math.radians(40))
    pu=Polygon(pp+[(.30,zz),(.30,.80),(-.30,.80),(-.30,zz)]); po=fromsec("punch",pu,-.92,.92,copper,.012); po.location.z=DH+ZC+LIFT
    sh.location.z=DH
    ram=fromsec("ram",sbox(-.46,.812,.46,5).difference(sbox(-.5,.98,-.44,1.0)).difference(sbox(.44,.98,.5,1.0)),-1.0,1.0,alu,.014); ram.location.z=po.location.z   # light ram holding the copper punch
else:   # finished bracket: long leg flat on the ground, flange up
    from mathutils import Matrix
    sh.matrix_world=Matrix.Translation((0,0,RI+T+.001))@Matrix.Rotation(h,4,'Y')@Matrix.Translation((0,0,-ZC))
    ACC=argv[7] if len(argv)>7 else "gauge"
    if ACC=="gauge":      # copper radius pin seated in the bend: same radius as the inside bend
        bpy.ops.mesh.primitive_cylinder_add(vertices=192,radius=RI*.985,depth=2*YW-.10,location=(.002,.03,RI+T+.003),rotation=(math.pi/2,0,0)); smooth(add(bpy.context.object,copper),.012,4)
    else:                 # copper socket screws in the long leg
        for y in (-.48,.48):
            bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=.15,depth=.13,location=(.78,y,T+.067)); hd=add(bpy.context.object,copper)
            bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.075,depth=.16,location=(.78,y,T+.135)); hx=bpy.context.object; hx.hide_render=True
            m=hd.modifiers.new("x","BOOLEAN"); m.object=hx; m.operation='DIFFERENCE'; smooth(hd,.014,4)
