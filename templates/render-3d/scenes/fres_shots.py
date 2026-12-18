TG=Vector((0.15,0.35,0.3))
def orb(el,dist,az=-105):
    e=math.radians(el); a=math.radians(az)
    return tuple(TG+Vector((dist*math.cos(e)*math.cos(a),dist*math.cos(e)*math.sin(a),dist*math.sin(e))))
for o in list(sc.objects):
    if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('card') and o.location.z>5: o.hide_render=True
shots={
 "orbit":(orb(EL,7.0),tuple(TG),50,0.0,8.0),
 "macro":((0.9,-3.2,0.62),(0.62,-0.62,0.45),100,0.0,2.8),
}
