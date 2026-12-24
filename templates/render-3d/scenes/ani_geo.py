# original dial. args: AN anisotropic, ROT anisotropic rotation
AN=float(argv[4]) if len(argv)>4 else 0.8
ROT=float(argv[5]) if len(argv)>5 else 0.0
IDX=float(argv[6]) if len(argv)>6 else -66
import bmesh
alu=mat("alu",hexc("#DAD6D0"),1.,.27,.5,("rings",34,.03))   # aniso>0 so mat() wires the radial tangent
[setattr(n,"rings_direction","Z") for n in alu.node_tree.nodes if n.type=="TEX_WAVE"]
pa=alu.node_tree.nodes["Principled BSDF"]; pa.inputs["Anisotropic"].default_value=AN; pa.inputs["Anisotropic Rotation"].default_value=ROT
side=mat("side",hexc("#B9B4AD"),1.,.26)
ring=mat("ring",hexc("#3A2A20"),0.,.42,0.,("noise",300,.05))
tick=mat("tick",hexc("#E9DDCB"),0.,.5)
copper=mat("copper",hexc("#A4643C"),1.,.26)
stone=mat("stone",hexc("#EFE6D9"),0.,.8,0.,("stone",14,.4))
backm=mat("back",hexc("#EFE6D9"),0.,.9)
def add(o,m): o.data.materials.append(m); return o
def smooth(o,ang=32):
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang)); return o
def rev(name,prof,m,N=720,mod=None):
    # surface of revolution, mod(theta,r,z)->r ; prof runs from axis/top outwards
    me=bpy.data.meshes.new(name); V=[];Fc=[]
    for i in range(N):
        t=2*math.pi*i/N
        for r,z in prof:
            q=mod(t,r,z) if mod else r; V.append((q*math.cos(t),q*math.sin(t),z))
    n=len(prof)
    for i in range(N):
        j=(i+1)%N
        for k in range(n-1): Fc.append((i*n+k,i*n+k+1,j*n+k+1,j*n+k))
    me.from_pydata(V,[],Fc); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m); return smooth(o)
def arc(cx,cz,r,a0,a1,n=10): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object,stone)
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,12,14),rotation=(math.radians(90),0,0)); add(bpy.context.object,backm)
# scale ring
rev("ring",[(1.18,.05)]+[(1.18,.12)]+arc(1.60,.10,.03,90,0)+[(1.63,0)],ring)
for i in range(72):
    t=2*math.pi*i/72; L=.17 if i%6==0 else .09
    bpy.ops.mesh.primitive_cube_add(size=1,location=((1.54-L/2)*math.cos(t),(1.54-L/2)*math.sin(t),.1305),rotation=(0,0,t)); o=bpy.context.object; o.scale=(L,.011,.003); add(o,tick)
# body with coin edge; the brushed face is a separate mesh so only it carries the anisotropy
K=80
def ss(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def coin(t,r,z): return r-.020*ss((z-.19)/.05)*ss((.51-z)/.05)*(0.5-0.5*math.cos(K*t))
rev("body",[(1.10,.06),(1.12,.09)]+[(1.12,.12+.40*i/60) for i in range(61)]+arc(1.095,.545,.025,0,90,8),side,K*20,coin)
rev("face",[(.36,.57),(.60,.57),(.85,.57),(1.095,.57)],alu)
rev("lip",arc(.36,.555,.015,90,180,6)+[(.345,.50),(.30,.50)],side)
rev("cap",[(0,.60),(.15,.60)]+arc(.275,.575,.025,90,0,8)+[(.30,.49)],alu)
# copper index, inlaid almost flush
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0)); ix=bpy.context.object; ix.scale=(.36,.045,.012); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); add(ix,copper)
md=ix.modifiers.new("b","BEVEL"); md.width=.004; md.segments=3; smooth(ix)
a_=math.radians(IDX); ix.location=(.86*math.cos(a_),.86*math.sin(a_),.569); ix.rotation_euler=(0,0,a_)
