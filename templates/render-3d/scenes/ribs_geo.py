import bmesh
STAGE=int(argv[4]) if len(argv)>4 else 3
absm = mat("abs", hexc("#D6C2A0"), 0., .48)
cop = mat("cop", hexc("#A4643C"), 0., .36, 0., None, .25)
stone = mat("stone", hexc("#F6F1E9"), 0., .8, 0., ("stone",14,.4))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
def bev(o,w=0.012,s=3):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=s; md.limit_method='ANGLE'; return o
bpy.ops.mesh.primitive_plane_add(size=40); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,9,10), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
LX,LY,T,WH=3.0,2.2,0.12,0.62
# tray as one solid: outer box minus inner pocket
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,WH/2)); tray=bpy.context.object; tray.scale=(LX,LY,WH)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,T+WH)); cut=bpy.context.object; cut.scale=(LX-2*T,LY-2*T,2*WH)
b=tray.modifiers.new("cut","BOOLEAN"); b.object=cut; b.operation='DIFFERENCE'
bpy.context.view_layer.objects.active=tray; bpy.ops.object.modifier_apply(modifier="cut")
bpy.data.objects.remove(cut)
tray.data.materials.clear(); add(tray,absm); bev(tray,0.018,4)
RT=0.072  # rib = 60% of wall
IX,IY=LX/2-T, LY/2-T
def rib(axis,pos,h,m):
    if axis=='x': loc=(0,pos,T-0.01+h/2); dim=(2*IX+0.02,RT,h)
    else: loc=(pos,0,T-0.01+h/2); dim=(RT,2*IY+0.02,h)
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.scale=dim; add(o,m); bev(o,0.01,3); return o
HL,HT=0.50,0.485
ribs=[]
if STAGE>=1: rib('x',0.0,HL,cop); rib('y',0.0,HT,absm)
if STAGE>=2: rib('y',-0.75,HT,absm); rib('y',0.75,HT,absm)
if STAGE>=3:
    rib('x',-0.55,HL-0.005,absm); rib('x',0.55,HL-0.005,absm)
# corner screw bosses
for sx in (-1,1):
    for sy in (-1,1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.11, depth=HL-0.03, location=(sx*(IX-0.16),sy*(IY-0.16),T-0.01+(HL-0.03)/2))
        o=bpy.context.object; add(o,absm); bev(o,0.01,3); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.05, depth=0.4, location=(sx*(IX-0.16),sy*(IY-0.16),HL)); h=bpy.context.object; h.hide_render=True
        bb=o.modifiers.new("h","BOOLEAN"); bb.object=h; bb.operation='DIFFERENCE'; o.modifiers.move(1,0)
