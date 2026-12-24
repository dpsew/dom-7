extends Node3D

const COLORS := ["375659","4e586d","5b443f","496259","454453"]
const PAINT := preload("res://assets/finish/paint.png")
const NORMAL := preload("res://assets/finish/paint_normal.png")
const ROUGH := preload("res://assets/finish/paint_rough.png")
var doors: Array[Dictionary] = []
var paints := {}
var pieces := {}
var host: Node
var steel: StandardMaterial3D
var edge: StandardMaterial3D

func finish(hex: String, metal := false) -> StandardMaterial3D:
	var key := hex+str(metal)
	if paints.has(key):
		return paints[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(hex)
	m.albedo_texture = PAINT
	m.normal_enabled = true
	m.normal_texture = NORMAL
	m.normal_scale = .64
	m.roughness_texture = ROUGH
	m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	m.metallic = .42 if metal else 0.0
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE*.8
	paints[key] = m
	return m

func block(parent: Node3D, pos: Vector3, size: Vector3, material: Material) -> MeshInstance3D:
	if not pieces.has(size):
		var b := BoxMesh.new()
		b.size = size
		pieces[size] = b
	var obj := MeshInstance3D.new()
	obj.mesh = pieces[size]
	obj.material_override = material
	obj.position = pos
	parent.add_child(obj)
	obj.visibility_range_end = 40
	return obj

func pipe(parent: Node3D, pos: Vector3, r: float, h: float, material: Material) -> MeshInstance3D:
	var c := CylinderMesh.new()
	c.top_radius = r
	c.bottom_radius = r
	c.height = h
	c.radial_segments = 12
	var obj := MeshInstance3D.new()
	obj.mesh = c
	obj.material_override = material
	obj.position = pos
	obj.visibility_range_end = 16
	parent.add_child(obj)
	return obj

func label(parent: Node3D, pos: Vector3, caption: String, scale_px: float, inside := false) -> void:
	var plate := Label3D.new()
	plate.text = caption
	plate.font_size = 64
	plate.pixel_size = scale_px
	plate.modulate = Color("e5daba")
	plate.outline_size = 1
	plate.position = pos
	plate.rotation.y = PI if inside else 0.0
	plate.visibility_range_end = 19
	parent.add_child(plate)

func leaf(parent: Node3D, sign_x: int, color: String) -> AnimatableBody3D:
	var body := AnimatableBody3D.new()
	body.sync_to_physics = false
	parent.add_child(body)
	body.position.x = sign_x*.827
	var x := -sign_x*.407
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(.814,2.27,.066)
	col.shape = shape
	col.position = Vector3(x,1.17,0)
	body.add_child(col)
	var paint := finish(color,true)
	block(body,col.position,shape.size,paint)
	for side in [-1,1]:
		for y in [.66,1.69]:
			block(body,Vector3(x,y,.039*side),Vector3(.64,.87,.018),edge)
			block(body,Vector3(x,y,.05*side),Vector3(.593,.82,.018),paint)
			for j in range(-2,3):
				block(body,Vector3(x+.095*j,y,.062*side),Vector3(.012,.68,.012),paint)
		block(body,Vector3(x,.137,.041*side),Vector3(.773,.164,.022),steel)
		var grip := -sign_x*.712
		pipe(body,Vector3(grip,1.14,.125*side),.019,.38,steel)
		for y in [.974,1.306]:
			pipe(body,Vector3(grip,y,.075*side),.018,.114,steel).rotation.x = PI/2
	for y in [.32,1.96]:
		pipe(body,Vector3(0,y,0),.032,.22,steel)
	return body

func build(main: Node) -> void:
	host = main
	steel = finish("af9980",true)
	edge = finish("262832",true)
	for i in main.ENTR_XS.size():
		var portal := Node3D.new()
		add_child(portal)
		portal.position = Vector3(main.ENTR_XS[i],0,9.81)
		var paint := finish(COLORS[i],true)
		var pair := [leaf(portal,-1,COLORS[i]),leaf(portal,1,COLORS[i])]
		doors.append({"portal":portal,"pair":pair,"open":false,"angle":0.0,"goal":0.0})
		main.interactives.append({"kind":"entry","pos":portal.position+Vector3.UP*1.33,"idx":i,"r":.87,"maxd":2.65})
		for s in [-1,1]:
			block(portal,Vector3(s*.882,1.17,.03),Vector3(.084,2.34,.53),paint)
			block(portal,Vector3(s*1.15,2.32,.68),Vector3(.052,.054,1.13),edge).rotation.x = -.63
			block(portal,Vector3(s*1.15,2.606,.76),Vector3(.062,.062,1.23),edge)
		block(portal,Vector3(0,2.327,.045),Vector3(1.84,.045,.52),edge)
		block(portal,Vector3(0,2.738,1.404),Vector3(2.64,.196,.06),paint)
		block(portal,Vector3(0,2.64,1.443),Vector3(2.66,.029,.03),steel)
		block(portal,Vector3(0,2.49,-.347),Vector3(1.24,.255,.043),paint)
		label(portal,Vector3(0,2.49,-.372),"ВЫХОД   •   "+str(i+1),.0025,true)
		block(portal,Vector3(1.41,1.43,.258),Vector3(.46,.52,.072),paint)
		label(portal,Vector3(1.41,1.45,.30),"№ "+str(i+1),.0033)
		for j in 4:
			block(portal,Vector3(0,.009,-.47-j*.11),Vector3(1.39,.014,.061),edge)
		# Diffuse lobby fixture, with its own light inside the closed doors.
		var globe := StandardMaterial3D.new()
		globe.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		globe.albedo_color = Color("ffdea3")
		pipe(portal,Vector3(0,2.96,-1.9),.217,.083,edge)
		pipe(portal,Vector3(0,2.89,-1.9),.17,.094,globe)
		var fill := OmniLight3D.new()
		fill.position = Vector3(.45,2.42,-1.84)
		fill.light_color = Color("ffdbab")
		fill.light_energy = 1.53
		fill.omni_range = 3.95
		fill.omni_attenuation = 1.04
		fill.distance_fade_enabled = true
		fill.distance_fade_begin = 9
		fill.distance_fade_length = 4
		portal.add_child(fill)
		var board := Vector3(-1.62,1.54,-.36)
		block(portal,board,Vector3(1.08,.85,.065),edge)
		block(portal,board-Vector3(0,0,.038),Vector3(1.01,.78,.025),finish("986749"))
		for j in 5:
			var paper := Node3D.new()
			portal.add_child(paper)
			paper.position = board+Vector3((j%3-1)*.31,.177-.341*floori(j/3.0),-.064)
			paper.rotation.z = .08*sin(i*4+j*5)
			block(paper,Vector3.ZERO,Vector3(.244,.30,.006),finish("ebd6ad" if j%2 else "dcd6ca"))
			for k in 5:
				block(paper,Vector3(0,.09-k*.038,-.005),Vector3(.14+.025*sin(j+k),.018 if k==0 else .006,.002),edge)
		for s in [-1,1]:
			block(portal,Vector3(1.56*s,1.50,-.35),Vector3(1.39,.036,.037),paint)
			block(portal,Vector3(1.56*s,.062,-.35),Vector3(1.39,.121,.042),edge)
		merge_detail(portal)
	for light in main.get_children():
		if light is OmniLight3D and absf(light.position.z-10.32)<.01 and absf(light.position.y-2.46)<.01:
			light.position.z = 10.84
			light.omni_range = 4.8
			light.light_energy = 2.05
			light.light_size = .19
			light.shadow_enabled = true
			light.distance_fade_enabled = true
			light.distance_fade_begin = 14
			light.distance_fade_shadow = 7
			light.distance_fade_length = 3
	apply_finishes(main.houses)

# Keep moving leaves separate. Bake fixed parts sharing a material into one surface.
func merge_detail(parent: Node3D) -> void:
	var batches := {}
	for child in parent.get_children():
		if child is AnimatableBody3D:
			merge_detail(child)
		if not child is MeshInstance3D:
			continue
		var mat: Material = child.material_override
		if not batches.has(mat):
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			batches[mat] = st
		batches[mat].append_from(child.mesh,0,child.transform)
		child.free()
	for mat in batches:
		var baked := MeshInstance3D.new()
		baked.mesh = batches[mat].commit()
		baked.material_override = mat
		parent.add_child(baked)

func toggle(i: int) -> void:
	var d := doors[i]
	var rel: Vector3 = host.player.global_position-d.portal.position
	if absf(rel.z)<.46 or (d.open and absf(rel.z)<1.23 and absf(rel.x)<1.15):
		host._show_toast("Отойди от двери на шаг")
		return
	d.open = not d.open
	d.goal = signf(rel.z)*PI*.5 if d.open else 0.0
	host._play_sfx("creak_1",-14.0,1.0)

func _physics_process(delta: float) -> void:
	for d in doors:
		if d.angle == d.goal:
			continue
		var rel: Vector3 = host.player.global_position-d.portal.position
		if not d.open and absf(rel.z)<1.18 and absf(rel.x)<1.15 and absf(rel.y)<2.4:
			d.open = true
			d.goal = signf(d.angle)*PI*.5
		d.angle = move_toward(d.angle,d.goal,delta*2.7)
		d.pair[0].rotation.y = d.angle
		d.pair[1].rotation.y = -d.angle

func apply_finishes(houses: Node) -> void:
	var variants := {}
	var count := 0
	var floors := 0
	for obj in houses.find_children("*","MeshInstance3D",true,false):
		var name_s := str(obj.name)
		var apartment := name_s.begins_with("Кв_")
		if not apartment and not name_s.begins_with("Э"):
			continue
		var seed_i := int(name_s.hash()%97)
		if apartment:
			count += 1
		for j in obj.mesh.get_surface_count():
			var src := obj.get_active_material(j) as StandardMaterial3D
			if not src:
				continue
			var nm := src.resource_name
			if "Краска_коридор_низ" in nm:
				floors += 1
				obj.set_surface_override_material(j,finish(["647e76","546e72","787467","536876","786762","657268","58535e"][(int(name_s.substr(1,1))+6)%7]))
				continue
			var wall := "Кв_обои" in nm or "Кв_краска" in nm
			var cloth := "Кв_одеяло" in nm or  "Кв_шторы" in nm or "Кв_обивка" in nm or "Кв_ковёр" in nm
			if not (wall or cloth or "Фасад_" in nm or "Краска_коридор_верх" in nm):
				continue
			var v := seed_i%11 if apartment else 0
			var key := nm+str(v)
			if cloth:
				if not variants.has(key):
					var textile := ShaderMaterial.new()
					textile.shader = preload("res://scripts/textile.gdshader")
					var kind := 0 if "ковёр" in nm else (1 if "обивка" in nm else (2 if "шторы" in nm else 3))
					textile.set_shader_parameter("dye",src.albedo_color*Color.from_hsv(float(v)/11,.205,.98))
					textile.set_shader_parameter("weave",kind)
					textile.set_shader_parameter("fiber",ROUGH)
					textile.set_shader_parameter("repeat_rate",[1.6,6.0,4.0,3.2][kind]*(1.0+.045*v))
					variants[key] = textile
				obj.set_surface_override_material(j,variants[key])
				continue
			if not variants.has(key):
				var m := src.duplicate() as StandardMaterial3D
				var shade := Color.from_hsv(float(v)/11,.19 if cloth else .105,.98)
				m.albedo_color *= shade if apartment else Color("d4d1ce")
				if not cloth:
					m.roughness_texture = ROUGH
					m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
					if not m.normal_texture:
						m.normal_enabled = true
						m.normal_texture = NORMAL
					m.normal_scale = .45 if wall else .82
				variants[key] = m
			obj.set_surface_override_material(j,variants[key])
	print("FINISH apartments=",count," lower_walls=",floors," variants=",variants.size())

func snapshot() -> Array:
	var values := []
	for d in doors:
		values.append(signf(d.goal))
	return values

func restore(values: Array) -> void:
	for i in doors.size():
		var d := doors[i]
		var direction := signf(float(values[i])) if i < values.size() else 0.0
		var rel: Vector3 = host.player.global_position-d.portal.position
		if direction == 0.0 and absf(rel.y)<2.4 and absf(rel.z)<.45 and absf(rel.x)<.86:
			direction = 1.0
		d.open = direction != 0.0
		d.goal = direction*PI*.5
		d.angle = d.goal
		d.pair[0].rotation.y = d.angle
		d.pair[1].rotation.y = -d.angle
