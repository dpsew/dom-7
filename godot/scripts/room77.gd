extends Node3D


var cache := {}

func mat(hex: String, texture := "", lit := false) -> StandardMaterial3D:
	var key := hex + texture + str(lit)
	if cache.has(key):
		return cache[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(hex)
	m.roughness = 0.68
	if texture != "":
		m.albedo_texture = load("res://assets/room77/"+texture+".png")
	if lit:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	cache[key] = m
	return m

func part(mesh: Mesh, p: Vector3, m: Material) -> MeshInstance3D:
	var obj := MeshInstance3D.new()
	obj.mesh = mesh
	obj.position = p
	obj.material_override = m
	obj.visibility_range_end = 14
	add_child(obj)
	return obj

# Sample bevel arcs more densely than the flat center of each face.
func pad(p: Vector3, size: Vector3, r: float, m: Material) -> MeshInstance3D:
	var key := str(size)+str(r)
	if not cache.has(key):
		var cube := BoxMesh.new()
		cube.size = Vector3.ONE * 2
		cube.subdivide_width = 6
		cube.subdivide_depth = 6
		cube.subdivide_height = 6
		var a := cube.get_mesh_arrays()
		var pts: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var norms: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var inner := size*0.5-Vector3.ONE*r
		for i in pts.size():
			var t := pts[i]
			var n := (t.abs()*7.0-Vector3.ONE).max(Vector3.ZERO)*t.sign()
			n = n.normalized()
			pts[i] = t.sign()*inner+n*r
			norms[i] = n
		a[Mesh.ARRAY_VERTEX] = pts
		a[Mesh.ARRAY_NORMAL] = norms
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		cache[key] = mesh
	return part(cache[key],p,m)

func disc(p: Vector3, radius: float, depth: float, m: Material, upright := false, taper := 1.0) -> MeshInstance3D:
	var c := CylinderMesh.new()
	c.height = depth
	c.top_radius = radius*taper
	c.bottom_radius = radius
	c.radial_segments = 28
	var obj := part(c,p,m)
	if not upright:
		obj.rotation.x = PI/2
	return obj

func build(main: Node) -> void:
	for lamp in main.get_children():
		if lamp is OmniLight3D and lamp.position.distance_to(Vector3(-30.391,17.65,8.62)) < .01:
			lamp.light_energy = .38
			lamp.omni_range = 3.4
		if lamp is OmniLight3D and lamp.position.distance_to(Vector3(-29.561,17.52,9.08)) < .01:
			lamp.light_energy = .12
			lamp.omni_range = 2.5
	for node in main.houses.find_children("ГГ_*","MeshInstance3D",true,false):
		if node.name.begins_with("ГГ_Экран") or node.name in ["ГГ_Кровать_плед","ГГ_Кровать_бельё","ГГ_Кровать_подушка","ГГ_Кресло","ГГ_ПК_корпус","ГГ_Окна_заколочены"]:
			node.hide()
	preload("res://scripts/room77_bed.gd").build(self)
	var shell := mat("d7bb9f")
	var ink := mat("282339")
	var brass := mat("bc794a")
	var wine := mat("713749")
	var trim := mat("bf7457")
	for x in [-30.1,-28.43]:
		for i in 8:
			var y := 17.36+i*.24
			var plank := pad(Vector3(x,y,9.411-i%2*.009),Vector3(1.60+.05*sin(i*7.3),.232,.038),.008,mat(["b49188","dbbda6","ba9691"][i%3],"pine"))
			plank.rotation.z = .012*sin(i*2+x)
			for side in [-1,1]:
				disc(Vector3(x+side*.674,y+.045*sin(i*3+side),9.378),.012,.026,ink)
	# Worn office chair with separate side bolsters and piping.
	pad(Vector3(-30.191,16.98,8.25),Vector3(.54,.132,.52),.064,wine)
	pad(Vector3(-30.191,17.37,7.91),Vector3(.49,.69,.122),.060,ink).rotation.x = -.12
	pad(Vector3(-30.191,17.39,7.97),Vector3(.44,.62,.12),.058,wine).rotation.x = -.12
	for s in [-1,1]:
		var x: float = -30.191+s*.204
		pad(Vector3(x,17.38,8),Vector3(.095,.60,.14),.046,wine).rotation.x = -.12
		pad(Vector3(x,17.38,7.925),Vector3(.018,.58,.018),.008,trim).rotation.x = -.12
		pad(Vector3(-30.191+s*.30,17.14,8.24),Vector3(.079,.061,.37),.029,ink)
		pad(Vector3(-30.191+s*.28,17.045,8.23),Vector3(.045,.17,.05),.018,ink)
	pad(Vector3(-30.191,17.61,7.86),Vector3(.38,.115,.087),.041,wine)
	# CRT and chat panel. Flat UVs keep text sharp.
	pad(Vector3(-30.251,17.34,9.27),Vector3(.23,.08,.22),.028,shell)
	pad(Vector3(-30.251,17.6,9.23),Vector3(.574,.446,.307),.053,shell)
	pad(Vector3(-30.251,17.62,9.082),Vector3(.506,.363,.05),.024,ink)
	for chat in [false,true]:
		var panel := QuadMesh.new()
		panel.size = Vector2(.40,.22) if chat else Vector2(.46,.318)
		part(panel,Vector3(-29.591,17.515,9.29) if chat else Vector3(-30.251,17.62,9.055),mat("ffffff","chat" if chat else "dusk",true)).rotation.y = PI
	for i in 5:
		disc(Vector3(-30.46+i*.026,17.418,9.078),.007,.019,ink)
	for x in [-30.776,-29.156]:
		pad(Vector3(x,17.416,9.298),Vector3(.137,.232,.185),.023,shell)
		disc(Vector3(x,17.394,9.204),.052,.015,ink)
		disc(Vector3(x,17.394,9.194),.026,.012,brass)
		disc(Vector3(x,17.48,9.204),.019,.015,ink)
	for j in 5:
		for i in 15:
			pad(Vector3(-30.618+i*.031,17.33,8.813+j*.031),Vector3(.028,.016,.027),.005,shell if i<12 else trim)
	pad(Vector3(-29.916,17.28,8.742),Vector3(1.96,.055,.06),.022,mat("966451","pine"))
	for i in 3:
		pad(Vector3(-29.141,16.67+i*.2,8.759),Vector3(.388,.185,.024),.011,mat("eac4af","pine"))
	# Ochre reading lamp with ribbed shade.
	var base := Vector3(-30.795,17.30,8.964)
	disc(base+Vector3(0,.018,0),.088,.036,ink,true,.83)
	disc(base+Vector3(0,.244,0),.012,.46,brass,true)
	disc(base+Vector3(0,.48,0),.14,.176,mat("ffbc72","",true),true,.58).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for y in [.394,.567]:
		disc(base+Vector3(0,y,0),.142 if y<.5 else .084,.009,brass,true).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var bulb := OmniLight3D.new()
	add_child(bulb)
	bulb.position = base+Vector3(.06,.347,-.03)
	bulb.light_color = Color("ffad67")
	bulb.light_energy = .84
	bulb.light_size = .086
	bulb.omni_range = 2.9
	bulb.omni_attenuation = 1.05
	bulb.shadow_enabled = true
	bulb.shadow_blur = 2.2
	bulb.distance_fade_enabled = true
	bulb.distance_fade_begin = 7
	bulb.distance_fade_length = 2

	# Cable above the desk and a pair of clipped keepsakes.
	for i in 32:
		var u := (i+.5)/32.0
		var x := -31.0+3.4*u
		var y := 18.82-.47*sin(PI*u)
		var p := Vector3(x,y,9.34)
		pad(p,Vector3(.117,.009,.009),.004,ink).rotation.z = atan(-.434*cos(PI*u))
		if i%3 == 1:
			disc(p-Vector3(0,.024,0),.009,.053,ink,true)
			var bead := SphereMesh.new()
			bead.radius = .023
			bead.height = .053
			part(bead,p-Vector3(0,.059,0),mat("ffd498","",true))
		if i in [6,17,20]:
			var card := pad(p-Vector3(0,.106,.02),Vector3(.174,.219,.005),.002,shell)
			card.rotation.z = .13 if i==17 else -.1
			var photo := QuadMesh.new()
			photo.size = Vector2(.149,.153)
			var picture := part(photo,p-Vector3(0,.09,.026),mat("c2ab9e","dusk") if i==17 else mat("51415e" if i==6 else "497078"))
			picture.rotation = Vector3(0,PI,-card.rotation.z)
			pad(p-Vector3(0,.012,.035),Vector3(.023,.066,.023),.006,brass)
	post = main.post_rect.material
	viewer = main.player

var viewer: Node3D
var post: ShaderMaterial
var last := -1.0

func _process(_delta: float) -> void:
	var offset := (viewer.global_position-Vector3(-29.1,17.4,7.25)).abs()
	var blend := 1.0-smoothstep(0.0,.65,maxf(offset.x-2.0,maxf(offset.y-1.35,offset.z-1.9)))
	if absf(last-blend) > .002:
		last = blend
		post.set_shader_parameter("grain",lerpf(.028,.009,blend))
		post.set_shader_parameter("aberration",lerpf(.55,.14,blend))
		post.set_shader_parameter("saturation",lerpf(1.10,1.01,blend))
