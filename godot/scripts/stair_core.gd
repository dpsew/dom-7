extends RefCounted

# Move the slab openings before Godot bakes trimesh collisions. The imported
# mesh is left intact so a clean reimport does not need any editor work.
static func prepare(houses: Node) -> void:
	for obj in houses.find_children("Э*","MeshInstance3D",true,false):
		var nm := str(obj.name)
		if nm.contains("_Лифт_") or nm.ends_with("_Лестница") or nm.ends_with("_Перила") or nm.ends_with("_Поручни") or nm.ends_with("_Парапет"):
			obj.free()
			continue
		if nm.contains("_Хлам_") and obj.mesh.get_aabb().get_center().z < -4.72:
			obj.position.z += 3.1
		var floor_mesh := nm.ends_with("_Пол") and not nm.begins_with("Э1_")
		if not floor_mesh and not nm.contains("_Стены_коридор_"):
			continue
		var mesh := ArrayMesh.new()
		for i in obj.mesh.get_surface_count():
			var a: Array = obj.mesh.surface_get_arrays(i)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			if floor_mesh:
				var tex: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
				for j in v.size():
					var p := v[j]
					var old := p
					if absf(p.z+1.5)<.002:
						p.z = -9.47
					elif absf(p.z-1.5)<.002:
						p.z = -4.72
					if absf(fposmod(p.x+44.49,17.796)-3.73)<.002:
						p.x += 1.37
					v[j] = p
					if tex.size()>j:
						tex[j] += Vector2(p.x-old.x,p.z-old.z)/1.8
				a[Mesh.ARRAY_VERTEX] = v
				if not tex.is_empty():
					a[Mesh.ARRAY_TEX_UV] = tex
			else:
				var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
				var keep := PackedInt32Array()
				for j in range(0,idx.size(),3):
					if absf(v[idx[j]].z)<.09 and absf(v[idx[j+1]].z)<.09 and absf(v[idx[j+2]].z)<.09:
						continue
					keep.append_array(idx.slice(j,j+3))
				a[Mesh.ARRAY_INDEX] = keep
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
			mesh.surface_set_material(i,obj.mesh.surface_get_material(i))
		obj.mesh = mesh

static func build(d, k: int, f: int) -> void:
	var root := StaticBody3D.new()
	d.add_child(root)
	root.position = Vector3(d.g.ENTR_XS[k],f*3.3,-4.72)
	var kit = d.kit
	var dark: Material = kit.finish("302f2e",true)
	var green: Material = kit.finish("596c60",true)
	var sand: Material = kit.finish("d6c6a4")
	var wood: Material = kit.finish("774529")
	var metal: Material = kit.finish("989289",true)
	var riser: Material = kit.finish("afa593")
	# Close the old side recess flush with the existing painted wall.
	d.box(root,Vector3(2.735,.75,8.37),Vector3(.37,1.5,1.26),green,true)
	d.box(root,Vector3(2.735,1.825,8.37),Vector3(.37,.65,1.26),sand,true)
	d.box(root,Vector3(0,-.014,7.104),Vector3(5.098,.04,14.208),d.tile)
	if f == 0:
		d.box(root,Vector3(0,-.014,-2.375),Vector3(5.098,.04,4.75),d.tile)
	# Deep central shaft and the lift car. Front faces the entrance (+Z).
	d.box(root,Vector3(0,.004,-.84),Vector3(1.79,.042,1.68),dark,true)
	d.box(root,Vector3(0,1.65,-1.68),Vector3(1.84,3.3,.12),green,true)
	d.box(root,Vector3(0,2.717,-.804),Vector3(1.78,1.166,1.61),green,true)
	d.box(root,Vector3(0,2.113,-.82),Vector3(.82,.03,.42),d.glow)
	d.box(root,Vector3(0,1.4,-1.602),Vector3(.71,.89,.023),metal)
	d.box(root,Vector3(0,.887,-1.55),Vector3(1.42,.04,.052),metal)
	for s in [-1,1]:
		var x: float = s*.86
		d.box(root,Vector3(x,1.65,-.82),Vector3(.115,3.30,1.64),green,true)
		d.box(root,Vector3(s*.693,1.08,0),Vector3(.406,2.16,.09),green,true)
		d.box(root,Vector3(s*.51,1.075,.056),Vector3(.042,2.15,.036),dark)
		d.box(root,Vector3(s*.862,1.65,.059),Vector3(.095,3.30,.11),dark)
		for j in 8:
			d.box(root,Vector3(s*.926,1.65,-.12-j*.203),Vector3(.016,3.30,.014),dark)
		for j in 4:
			d.box(root,Vector3(s*.93,.18+j*.88,-.83),Vector3(.035,.042,1.67),dark)
	d.box(root,Vector3(0,2.212,.045),Vector3(1.69,.128,.1),dark)
	d.box(root,Vector3(0,2.48,.042),Vector3(.55,.27,.078),dark)
	kit.label(root,Vector3(0,2.48,.086),str(f+1),.0033)
	d.box(root,Vector3(.683,1.34,.056),Vector3(.123,.245,.035),metal)
	kit.pipe(root,Vector3(.683,1.34,.091),.039,.04,d.glow).rotation.x = PI/2
	d.box(root,Vector3(.48,1.3,-1.56),Vector3(.232,.59,.086),dark)
	for j in 7:
		kit.pipe(root,Vector3(.43+(j%2)*.102,1.1+floori(j/2.0)*.12,-1.49),.033,.043,metal).rotation.x = PI/2
		kit.label(root,Vector3(.43+(j%2)*.102,1.1+floori(j/2.0)*.12,-1.463),str(j+1),.00068)
	d.box(root,Vector3(0,.015,.025),Vector3(.982,.034,.186),metal)
	# The two flights run in opposite directions on either side of the lift.
	if f<6:
		d.box(root,Vector3(0,1.54,-3.59),Vector3(5.098,.22,2.32),d.concrete,true)
		d.box(root,Vector3(0,1.652,-3.59),Vector3(5.09,.009,2.318),d.tile)
		for run in 2:
			var side := -1 if run==0 else 1
			var ax := side*1.68
			var slope := .550 if run==0 else -.550
			var mid := .825+1.65*run
			d.box(root,Vector3(ax,mid-.18,-1.215),Vector3(1.58,.176,2.96),d.concrete).rotation.x = slope
			for step in 9:
				var z := -.135-step*.27 if run==0 else -2.295+step*.27
				var y := 1.65*run+.165*(step+1)
				d.box(root,Vector3(ax,y-.11,z),Vector3(1.58,.22,.27),riser)
				d.box(root,Vector3(ax,y-.012,z-side*.127),Vector3(1.58,.034,.036),d.concrete)
			# Painted balusters, oak cap and iron lower stringer.
			for rail in [1.025,2.414]:
				var rx: float = side*rail
				for j in 18:
					var u := (j+.5)/18.0
					var h := mid+(u-.5)*1.49
					var z := -2.43*u if run==0 else -2.43*(1-u)
					d.box(root,Vector3(rx,h+.46,z),Vector3(.024,.955,.024),dark)
					if j%3==1:
						d.box(root,Vector3(rx,h+.54,z),Vector3(.045,.082,.045),green)
				for height in [.196,.91,.956]:
					var cap: bool = height>.94
					d.box(root,Vector3(rx,mid+height,-1.215),Vector3(.078 if cap else .036,.058 if cap else .03,2.87),wood if cap else dark).rotation.x = slope
		# Guard the gap at the back of the shaft.
		d.box(root,Vector3(0,2.119,-2.439),Vector3(1.96,.93,.054),green,true)
		d.box(root,Vector3(0,2.612,-2.439),Vector3(2.06,.062,.088),wood)
		# Recessed lightbox representing a frosted stair window.
		var glass: Material = kit.finish("899ba6")
		glass.emission_enabled = true
		glass.emission = Color("536884")
		glass.emission_energy_multiplier = .66
		d.box(root,Vector3(0,3.12,-4.695),Vector3(2.23,2.19,.066),glass)
		for j in range(-2,3):
			d.box(root,Vector3(j*.553,3.12,-4.64),Vector3(.058,2.24,.088),sand)
		for h in [2.013,3.58,4.214]:
			d.box(root,Vector3(0,h,-4.627),Vector3(2.29,.058,.09),sand)
		d.box(root,Vector3(0,1.966,-4.52),Vector3(2.46,.075,.39),riser)
		lamp(root,Vector3(0,3.62,-3.89),Color("b7cfff"),1.36)
	else:
		d.box(root,Vector3(-1.714,.481,-.005),Vector3(1.61,.962,.087),green,true)
		d.box(root,Vector3(-1.714,.975,-.005),Vector3(1.63,.058,.133),wood)
	# Edge guards between adjacent flights, with colliders to prevent falls.
	for side in [-1,1]:
		var x: float = side*.865
		d.box(root,Vector3(x,1.65,-2.085),Vector3(.1,3.3,.69),green,true)
		for j in 3:
			d.box(root,Vector3(x+side*.06,1.65,-1.8-j*.25),Vector3(.04,3.30,.032),dark)
	d.box(root,Vector3(0,2.925,1.66),Vector3(.49,.11,.302),dark)
	d.box(root,Vector3(0,2.838,1.66),Vector3(.40,.071,.245),d.glow)
	lamp(root,Vector3(0,2.54,1.66),Color("ffdfaf"),1.84)
	lamp(root,Vector3(0,1.86,-.92),Color("ffe6be"),.55)
	kit.merge_detail(root)
	for part in root.get_children():
		if part is MeshInstance3D:
			part.visibility_range_end = 32.0
			part.visibility_range_end_margin = 2.0

static func lamp(root: Node3D, at: Vector3, tint: Color, energy: float) -> void:
	var light := OmniLight3D.new()
	root.add_child(light)
	light.position = at
	light.light_color = tint
	light.light_energy = energy
	light.omni_range = 2.65 if energy<1 else 4.6
	light.omni_attenuation = 1.06
	light.distance_fade_enabled = true
	light.distance_fade_begin = 7
	light.distance_fade_length = 3
