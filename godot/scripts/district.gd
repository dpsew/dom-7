extends Node3D

var kit
var g
var concrete: Material
var tile: Material
var enamel: Material
var trim: Material
var glow: StandardMaterial3D

func surface(id: String, scale_m: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://scripts/district.gdshader")
	m.set_shader_parameter("pigment",load("res://assets/district/"+id+".png"))
	m.set_shader_parameter("relief",load("res://assets/district/"+id+"_pack.png"))
	m.set_shader_parameter("metres",scale_m)
	m.set_shader_parameter("masonry",id=="brick")
	return m

func box(root: Node3D, at: Vector3, size: Vector3, m: Material, solid := false) -> MeshInstance3D:
	if solid:
		var cs := CollisionShape3D.new()
		var shape := BoxShape3D.new()
		shape.size = size
		cs.shape = shape
		cs.position = at
		root.add_child(cs)
	return kit.block(root,at,size,m)

func build(main: Node) -> void:
	g = main
	kit = g.entry_set
	if not kit:
		kit = preload("res://scripts/house_finish.gd").new()
		add_child(kit)
	tile = surface("mosaic",2.4)
	var brick := surface("brick",4.16)
	var paving := surface("paving",6.6)
	concrete = kit.finish("8d877d")
	enamel = kit.finish("617168",true)
	trim = kit.finish("514b43",true)
	glow = StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color = Color("ffe7bf")
	for obj in g.houses.find_children("*","MeshInstance3D",true,false):
		var nm := str(obj.name)
		if nm in ["Деревья_мёртвые","Цоколь"]:
			var skin := ShaderMaterial.new()
			skin.shader = preload("res://scripts/weathering.gdshader")
			skin.set_shader_parameter("surface_noise",preload("res://assets/finish/paint_rough.png"))
			skin.set_shader_parameter("stone",nm=="Цоколь")
			obj.material_override = skin


		if "Стены_наружные" in nm and not nm.begins_with("Э1_"):
			obj.material_override = brick
		elif "асфальт" in nm.to_lower() or "тротуар" in nm.to_lower():
			obj.material_override = paving
		elif "Крыльца_и_козырьки" in nm or nm.ends_with("_Лестница"):
			obj.material_override = concrete
		elif nm.ends_with("_Парапет") and nm.begins_with("Э"):
			obj.hide() # Retain the safety collider behind the new rails.
		elif nm.ends_with("_Перила"):
			obj.material_override = trim
		elif "Бельё" in nm and not nm.begins_with("ГГ_"):
			for idx in obj.mesh.get_surface_count():
				var cloth := obj.get_active_material(idx) as StandardMaterial3D
				if cloth:
					var faded := cloth.duplicate() as StandardMaterial3D
					faded.albedo_color = faded.albedo_color.lerp(Color("716b65"),.55)
					obj.set_surface_override_material(idx,faded)
		elif "Фонарь" in nm or "Фонари" in nm:
			for j in obj.mesh.get_surface_count():
				var m := obj.get_active_material(j) as StandardMaterial3D
				if m and m.emission_enabled:
					var dim := m.duplicate() as StandardMaterial3D
					dim.emission_energy_multiplier = 1.35
					dim.emission = Color("ffe4bc")
					obj.set_surface_override_material(j,dim)
	for lamp in g.get_children():
		if lamp is OmniLight3D and absf(lamp.position.y-4.88)<.02:
			lamp.light_color = Color("ffd29b")
			lamp.light_energy = 5.25
			lamp.light_volumetric_fog_energy = .63
	for k in 5:
		exterior(k)
		crown(Vector3([-44.5,-13.0,2.0,16.5,32.0][k],0,[14.0,13.8,14.0,14.5,13.6][k]),k)
		for f in 7:
			landing(k,f)
	period_details()

func exterior(k: int) -> void:
	var root := Node3D.new()
	add_child(root)
	root.position = Vector3(g.ENTR_XS[k],0,10)
	# Galvanised downpipes, collars, offsets and splash blocks.
	var zinc: Material = kit.finish("787a75",true)
	var x := -2.19
	kit.pipe(root,Vector3(x,11.66,.18),.087,22.7,zinc)
	for i in 14:
		kit.pipe(root,Vector3(x,.65+i*1.65,.18),.103,.092,trim)
		box(root,Vector3(x,.65+i*1.65,.089),Vector3(.21,.045,.18),trim)
	kit.pipe(root,Vector3(x,.155,.34),.088,.48,zinc).rotation.x = -.78
	box(root,Vector3(x,-.29,.65),Vector3(.42,.31,.83),concrete)
	for s in [-1,1]:
		var rx: float = s*1.31
		for p in [Vector3(rx,.35,.24),Vector3(rx,.35,.92),Vector3(rx,.15,1.39)]:
			kit.pipe(root,p,.026,1.02,trim)
		kit.pipe(root,Vector3(rx,.85,.58),.036,.74,enamel).rotation.x = PI/2
		kit.pipe(root,Vector3(rx,.75,1.155),.036,.555,enamel).rotation.x = 1.97
	# Paired concrete band below the eaves, with a projecting drip edge.
	box(root,Vector3(6.348,22.95,.13),Vector3(17.796,.24,.34),concrete)
	box(root,Vector3(6.348,23.10,.22),Vector3(17.796,.065,.53),trim)
	kit.merge_detail(root)

func landing(k: int, f: int) -> void:
	preload("res://scripts/stair_core.gd").build(self,k,f)


# Fine winter branches sit on the original trunk positions. One draw per tree.
func crown(at: Vector3, seed_i: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7900+seed_i
	var limbs: Array[Transform3D] = []
	for j in 14:
		var a := 2.40*j
		var start := Vector3(0,3.0+j*.196,0)
		var d := Vector3(cos(a),rng.randf_range(.54,1.95),sin(a)).normalized()
		twig(limbs,rng,start,d,rng.randf_range(1.14,1.79),.047,4)
	var wood := CylinderMesh.new()
	wood.radial_segments = 5
	wood.rings = 0
	wood.height = 1
	wood.top_radius = .53
	wood.bottom_radius = 1
	wood.cap_top = false
	wood.cap_bottom = false
	wood.material = kit.finish("554438")
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = wood
	batch.instance_count = limbs.size()
	for i in limbs.size():
		batch.set_instance_transform(i,limbs[i])
	var tree := MultiMeshInstance3D.new()
	tree.multimesh = batch
	tree.position = at
	tree.visibility_range_end = 53
	tree.visibility_range_end_margin = 3
	tree.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(tree)

func twig(limbs: Array[Transform3D], rng: RandomNumberGenerator, p: Vector3, d: Vector3, length_m: float, radius: float, depth: int) -> void:
	var v := d.cross(Vector3.RIGHT).normalized()
	var axes := Basis(v*radius,d*length_m,v.cross(d)*radius)
	limbs.append(Transform3D(axes,p+d*length_m*.5))
	if depth == 0:
		return
	for n in 3:
		var bend := Vector3(rng.randf_range(-.72,.72),rng.randf_range(-.33,.49),rng.randf_range(-.72,.72))
		twig(limbs,rng,p+d*length_m*(1.0-n*.17),(d+bend).normalized(),length_m*rng.randf_range(.56,.77),radius*.60,depth-1)

# Replace the malformed cable export with conduits confined to the top landing.
func period_details() -> void:
	var iron: Material = kit.finish("363632",true)
	var zinc: Material = kit.finish("88887b",true)
	var paper: Material = kit.finish("dfd2af")
	var blue: Material = kit.finish("587787")
	var red: Material = kit.finish("834738",true)
	for k in 5:
		var root := Node3D.new()
		add_child(root)
		root.position = Vector3(g.ENTR_XS[k],0,0)
		for n in 3:
			kit.pipe(root,Vector3(2.34-n*.047,22.68,2.14),.014,13.7,iron).rotation.x = PI/2
		for n in 9:
			box(root,Vector3(2.36,22.68,-4.3+n*1.57),Vector3(.36,.045,.036),zinc)
		box(root,Vector3(2.35,2.43,3.65),Vector3(.41,.11,.81),iron)
		box(root,Vector3(2.31,2.36,3.65),Vector3(.28,.06,.63),glow)
		preload("res://scripts/stair_core.gd").lamp(root,Vector3(1.78,2.23,3.65),Color("ffe2ac"),.76)
		# Old lift recess now holds three banks of seven mailboxes.
		box(root,Vector3(2.51,1.38,3.65),Vector3(.12,1.22,1.24),iron)
		for j in 21:
			var y := 1.885-(j%7)*.168
			var z := 3.25+floorf(j/7.0)*.4
			box(root,Vector3(2.424,y,z),Vector3(.066,.159,.389),blue if (j+k)%8 else enamel)
			box(root,Vector3(2.387,y+.039,z),Vector3(.011,.024,.289),iron)
			kit.pipe(root,Vector3(2.377,y-.032,z+.133),.018,.024,zinc).rotation.z = PI/2
			if (j+3*k)%5==1:
				box(root,Vector3(2.352,y+.058,z),Vector3(.092,.004,.215),paper).rotation.z = -.52
		for f in 7:
			var h := f*3.3
			box(root,Vector3(2.48,h+2.77,3.65),Vector3(.145,.065,10.9),iron)
			for i in 6:
				box(root,Vector3(2.46,h+2.77,-1.1+i*1.86),Vector3(.18,.094,.04),zinc)
			if f>0:
				box(root,Vector3(2.498,h+1.38,3.65),Vector3(.115,1.6,1.22),iron)
				for s in [-1,1]:
					box(root,Vector3(2.421,h+1.38,3.65+s*.3),Vector3(.05,1.54,.58),enamel)
					for n in 5:
						box(root,Vector3(2.39,h+1.94-n*.038,3.65+s*.3),Vector3(.02,.016,.34),iron)
					box(root,Vector3(2.38,h+1.39,3.65+s*.091),Vector3(.047,.12,.03),zinc)
		kit.merge_detail(root)
	# Closed kiosk, painted metal siding and layers of tear-off ads.
	var kiosk := Node3D.new()
	add_child(kiosk)
	kiosk.position = Vector3(-20.3,0,15.6)
	box(kiosk,Vector3(0,.78,.017),Vector3(2.61,2.45,.046),enamel)
	for n in 23:
		box(kiosk,Vector3(-1.265+n*.115,.78,.05),Vector3(.031,2.44,.033),enamel)
	for n in 20:
		box(kiosk,Vector3(-1.319,.78,-.04-n*.115),Vector3(.045,2.44,.041),enamel)
	box(kiosk,Vector3(-1.304,.78,-1.15),Vector3(.023,2.44,2.3),enamel)
	for y in [-.24,1.91]:
		box(kiosk,Vector3(0,y,.068),Vector3(2.67,.12,.052),red)
	box(kiosk,Vector3(-.17,1.09,.08),Vector3(1.68,1.03,.052),iron)
	for i in 6:
		var x := -.72+(i%3)*.536
		var y := 1.33-floorf(i/3.0)*.456
		var sheet := Node3D.new()
		kiosk.add_child(sheet)
		sheet.position = Vector3(x,y,.113)
		sheet.rotation.z = sin(i*4.1)*.083
		box(sheet,Vector3.ZERO,Vector3(.43,.393,.006),paper if i!=3 else zinc)
		kit.label(sheet,Vector3(0,.109,.007),["СНИМУ","РЕМОНТ ТВ","ПРОПАЛ","КАБЕЛЬНОЕ","ЗВОНИ","ПЕРЕЕЗД"][i],.00094)
		var title := sheet.get_child(-1) as Label3D
		title.modulate = Color("392820")
		for n in 5:
			box(sheet,Vector3(0,.04-n*.024,.005),Vector3(.28+sin(i+n)*.056,.009,.002),iron)
		for n in 9:
			if (n+i)%4:
				box(sheet,Vector3(-.18+n*.045,-.21,.014),Vector3(.041,.115,.003),paper).rotation.x = -.24
		kit.merge_detail(sheet)
	kit.merge_detail(kiosk)
