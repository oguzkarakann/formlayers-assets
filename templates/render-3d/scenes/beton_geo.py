import random
random.seed(7)
stone = mat("stone", hexc("#EDE4D6"), 0., .85, 0., ("stone",14,.3))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
copper = mat("copper", hexc("#A4643C"), 1., .28, 0.)
def concrete():
    m=bpy.data.materials.new("conc"); m.use_nodes=True; nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value=0.88
    tc=nt.nodes.new("ShaderNodeTexCoord"); oi=nt.nodes.new("ShaderNodeObjectInfo")
    off=nt.nodes.new("ShaderNodeVectorMath"); off.operation='ADD'
    sc_=nt.nodes.new("ShaderNodeVectorMath"); sc_.operation='SCALE'; sc_.inputs["Scale"].default_value=37.0
    nt.links.new(oi.outputs["Random"],sc_.inputs[0]); nt.links.new(tc.outputs["Object"],off.inputs[0]); nt.links.new(sc_.outputs[0],off.inputs[1])
    # stretch along x for long grain
    mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(0.22,0.22,1.0)
    nt.links.new(off.outputs[0],mp.inputs[0])
    wv=nt.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='Z'
    wv.inputs["Scale"].default_value=7.0; wv.inputs["Distortion"].default_value=7.0; wv.inputs["Detail"].default_value=7; wv.inputs["Detail Scale"].default_value=1.6
    nt.links.new(mp.outputs[0],wv.inputs[0])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=420; nz.inputs["Detail"].default_value=8
    nt.links.new(tc.outputs["Object"],nz.inputs[0])
    vor=nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value=160
    nt.links.new(tc.outputs["Object"],vor.inputs[0])
    pore=nt.nodes.new("ShaderNodeMath"); pore.operation='GREATER_THAN'; pore.inputs[1].default_value=0.0
    nt.links.new(vor.outputs["Distance"],pore.inputs[0])
    lt=nt.nodes.new("ShaderNodeMath"); lt.operation='LESS_THAN'; lt.inputs[1].default_value=0.09
    nt.links.new(vor.outputs["Distance"],lt.inputs[0])
    b1=nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value=0.5; b1.inputs["Distance"].default_value=0.01
    nt.links.new(wv.outputs["Color"],b1.inputs["Height"])
    b2=nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value=0.35; b2.inputs["Distance"].default_value=0.004
    nt.links.new(nz.outputs[0],b2.inputs["Height"]); nt.links.new(b1.outputs[0],b2.inputs["Normal"])
    inv=nt.nodes.new("ShaderNodeMath"); inv.operation='MULTIPLY'; inv.inputs[1].default_value=-1.0
    nt.links.new(lt.outputs[0],inv.inputs[0])
    b3=nt.nodes.new("ShaderNodeBump"); b3.inputs["Strength"].default_value=0.6; b3.inputs["Distance"].default_value=0.006
    nt.links.new(inv.outputs[0],b3.inputs["Height"]); nt.links.new(b2.outputs[0],b3.inputs["Normal"])
    nt.links.new(b3.outputs[0],p.inputs["Normal"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=hexc("#5E5953"); cr.color_ramp.elements[1].color=hexc("#8C867D")
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='FLOAT'; mx.inputs[0].default_value=0.1
    nt.links.new(nz.outputs[0],mx.inputs[2]); nt.links.new(wv.outputs["Fac"],mx.inputs[3])
    nt.links.new(mx.outputs[0],cr.inputs[0])
    dk=nt.nodes.new("ShaderNodeMixRGB"); dk.blend_type='MULTIPLY'; dk.inputs[2].default_value=(0.55,0.53,0.5,1)
    nt.links.new(lt.outputs[0],dk.inputs[0]); nt.links.new(cr.outputs[0],dk.inputs[1])
    bl=nt.nodes.new("ShaderNodeTexNoise"); bl.inputs["Scale"].default_value=2.5; bl.inputs["Detail"].default_value=4
    nt.links.new(tc.outputs["Object"],bl.inputs[0])
    br=nt.nodes.new("ShaderNodeMapRange"); br.inputs[3].default_value=0.8; br.inputs[4].default_value=1.12
    nt.links.new(bl.outputs[0],br.inputs[0])
    m2=nt.nodes.new("ShaderNodeVectorMath"); m2.operation='SCALE'
    nt.links.new(dk.outputs[0],m2.inputs[0]); nt.links.new(br.outputs[0],m2.inputs["Scale"])
    rr=nt.nodes.new("ShaderNodeMapRange"); rr.inputs[3].default_value=0.86; rr.inputs[4].default_value=1.1
    nt.links.new(oi.outputs["Random"],rr.inputs[0])
    m3=nt.nodes.new("ShaderNodeVectorMath"); m3.operation='SCALE'
    nt.links.new(m2.outputs[0],m3.inputs[0]); nt.links.new(rr.outputs[0],m3.inputs["Scale"])
    nt.links.new(m3.outputs[0],p.inputs["Base Color"])
    return m
conc=concrete()
def add(o,m): o.data.materials.append(m); return o
def bev(o,w=0.012,s=3):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=s; md.limit_method='ANGLE'; return o
def box(x0,x1,y0,y1,z0,z1,m=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); o=bpy.context.object
    o.scale=(x1-x0,y1-y0,z1-z0); bpy.ops.object.transform_apply(scale=True)
    if m: add(o,m)
    return o
def cut(o,c):
    c.hide_render=True; c.hide_viewport=True
    md=o.modifiers.new("c","BOOLEAN"); md.object=c; md.operation='DIFFERENCE'; md.solver='EXACT'; return o
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,12,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
BH=0.18; N=9; X0,X1=-1.1,1.1; Y0,Y1=-0.6,0.6
ties=[(-0.55,2),(0.55,2),(-0.55,6),(0.55,6)]
INL=4
for k in range(N):
    z0=k*BH; z1=z0+BH
    dy=random.uniform(-0.006,0.006); dx=random.uniform(-0.004,0.004)
    s=box(X0+dx,X1+dx,Y0+dy,Y1,z0,z1,conc)
    bev(s,0.0025,2)
    for tx,tk in ties:
        if tk==k:
            bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=0.034,depth=0.12,location=(tx,Y0+dy,z0+BH/2),rotation=(math.radians(90),0,0)); cut(s,bpy.context.object)
            bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=0.0345,depth=0.4,location=(X0+dx,tx*0.7,z0+BH/2),rotation=(0,math.radians(90),0)); cut(s,bpy.context.object)
    if k==INL:
        cut(s,box(X0-0.1,X1+0.1,Y0-0.1,Y0+0.012+dy,z0+0.082,z0+0.094))
        cut(s,box(X0-0.1,X0+0.012+dx,Y0-0.1,Y1+0.1,z0+0.082,z0+0.094))
        box(X0+0.001+dx,X1,Y0+0.001+dy,Y0+0.013+dy,z0+0.0825,z0+0.0935,copper)
        box(X0+0.001+dx,X0+0.013+dx,Y0+0.0135+dy,Y1,z0+0.0825,z0+0.0935,copper)
