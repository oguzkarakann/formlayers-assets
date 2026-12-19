for o in list(sc.objects):
    if o.type=='LIGHT' or (o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('card')):
        bpy.data.objects.remove(o, do_unlink=True)
sc.unit_settings.scale_length=0.06
nt=w.node_tree; N=nt.nodes; Lk=nt.links
bg=N["Background"]
def node(t,**kw):
    n=N.new(t)
    for k,v in kw.items(): setattr(n,k,v)
    return n
tc=node("ShaderNodeTexCoord"); mp=node("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,0,math.radians(ROT))
Lk.new(tc.outputs["Generated"],mp.inputs["Vector"]); nm=node("ShaderNodeVectorMath",operation='NORMALIZE'); Lk.new(mp.outputs[0],nm.inputs[0])
sp=node("ShaderNodeSeparateXYZ"); Lk.new(nm.outputs[0],sp.inputs[0])
def mr(sock,a,b,lo=0.,hi=1.):
    m=node("ShaderNodeMapRange",interpolation_type='SMOOTHSTEP'); m.inputs[1].default_value=a; m.inputs[2].default_value=b; m.inputs[3].default_value=lo; m.inputs[4].default_value=hi
    Lk.new(sock,m.inputs[0]); return m.outputs[0]
def math_(op,a,b):
    m=node("ShaderNodeMath",operation=op)
    for i,v in enumerate((a,b)):
        if isinstance(v,(int,float)): m.inputs[i].default_value=v
        else: Lk.new(v,m.inputs[i])
    return m.outputs[0]
def dotdir(v):
    dm=node("ShaderNodeVectorMath",operation='DOT_PRODUCT'); Lk.new(nm.outputs[0],dm.inputs[0]); vv=Vector(v).normalized(); dm.inputs[1].default_value=tuple(vv); return dm.outputs["Value"]
if WM=="gray":
    bg.inputs[0].default_value=(0.42,0.42,0.42,1); bg.inputs[1].default_value=1.0
    sc.view_settings.exposure=0.3
elif WM=="studio":
    top=math_('MULTIPLY',mr(sp.outputs[2],0.8,0.9,0,6),mr(sp.outputs[0],0.25,0.18,0,1))
    side=math_('MULTIPLY',mr(dotdir((0.97,0.24,0)),0.93,0.955,0,7),mr(sp.outputs[2],0.55,0.45,0,1))
    side=math_('MULTIPLY',side,mr(sp.outputs[2],-0.15,-0.05,0,1))
    back=math_('MULTIPLY',mr(dotdir((-0.6,0.8,0)),0.975,0.985,0,5),math_('MULTIPLY',mr(sp.outputs[2],0.45,0.5,0,1),mr(sp.outputs[2],0.75,0.7,0,1)))
    L=math_('ADD',math_('ADD',top,side),math_('ADD',back,0.025))
    bg.inputs[0].default_value=(1,0.95,0.88,1); Lk.new(L,bg.inputs[1])
    sc.view_settings.exposure=-0.3
else:
    cr=node("ShaderNodeValToRGB"); Lk.new(sp.outputs[2],cr.inputs[0])
    els=cr.color_ramp.elements; els[0].position=0.0; els[0].color=hexc("#F2A35E"); els[1].position=0.35; els[1].color=hexc("#3E4766")
    e=els.new(0.08); e.color=hexc("#D98872")
    gd=mr(sp.outputs[2],-0.02,0.0,0,1)
    mx=node("ShaderNodeMix",data_type='RGBA'); Lk.new(gd,mx.inputs[0]); mx.inputs[6].default_value=hexc("#2A1E18"); Lk.new(cr.outputs[0],mx.inputs[7])
    sd=dotdir((0.85,-0.5,0.07))
    sun=mr(sd,0.9993,0.9997,0,300); glow=mr(sd,0.85,1.0,0,4)
    st=math_('ADD',math_('ADD',sun,glow),1.2)
    bg.inputs[1].default_value=1.0
    em=node("ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); em.inputs[0].default_value=1.0
    Lk.new(mx.outputs[2],em.inputs[6]); cm=node("ShaderNodeCombineColor"); Lk.new(st,cm.inputs[0]); Lk.new(st,cm.inputs[1]); Lk.new(st,cm.inputs[2]); Lk.new(cm.outputs[0],em.inputs[7])
    Lk.new(em.outputs[2],bg.inputs[0])
    sc.view_settings.exposure=0.8
shots={
 "hero":((3.4,-4.6,2.7),(0,0,0.8),70,0.0,6.0),
 "seq":((3.6,-4.9,3.0),(0,0,0.85),65,0.0,9.0),
 "macro":((1.75,-2.3,2.35),(0.1,-0.15,1.45),100,0.0,2.8),
}
