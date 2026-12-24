extends RefCounted

# Dimensions are metres in the imported apartment's world coordinates.
static func build(root: Node3D) -> void:
	var linen := _fabric(Color("d9b9a0"), false)
	_soft_box(root, "Linen", Vector3(-27.582,16.92,8.295), Vector3(0.441,0.081,1.005), 0.15, linen)
	_soft_box(root, "Pillow", Vector3(-27.608,17.064,7.528), Vector3(0.355,0.096,0.223), 0.51, _fabric(Color("fbe1bd"), false))
	var quilt := _fabric(Color("90415b"), true)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in range(81):
		var v := j / 80.0
		for i in range(81):
			var u := i / 80.0
			var side := maxf(0.0, (0.21-u)/0.21)
			var end := maxf(0.0, (v-0.85)/0.15)
			var x := -28.048 + (u-0.21)*1.19 + 0.202*side*side
			var z := 8.02 + 1.55*v - 0.177*end*end + 0.046*sin(7.0*u+0.8)*(1.0-v)
			var ripple := sin(29.0*u+3.4*sin(5.0*v)) + 0.53*sin(52.0*u-11.0*v)
			x -= side*0.026*cos(v*32.0)
			z += end*ripple*0.019
			var y := 17.062 - 0.357*side*side - 0.207*end*end + 0.155*side*end
			y += 0.016*ripple + 0.009*sin(v*38.0+u*11.0)
			y += 0.074*exp(-pow((u-0.62)/0.23,2.0)-pow((v-0.34)/0.24,2.0))
			# Turned cuff and piping at the top edge.
			y += 0.042*exp(-pow((v-0.093)/0.039,2.0))
			if j == 0 or i == 80 or i == 0 or j == 80:
				y -= 0.044
			st.set_uv(Vector2(u*1.25,v*1.55))
			st.add_vertex(Vector3(x,y,z))
	_finish(root, st, 80, 80, quilt, "FoldedQuilt")

static func _sp(x: float, p: float) -> float:
	return signf(x)*pow(absf(x),p)

static func _soft_box(root: Node3D, title: String, center: Vector3, half_size: Vector3, power: float, mat: Material) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in range(33):
		var lat := PI*(j/32.0-0.5)
		for i in range(65):
			var lon := TAU*i/64.0
			var r := _sp(cos(lat),power)
			var point := Vector3(r*_sp(cos(lon),power), _sp(sin(lat),power), r*_sp(sin(lon),power))
			if title == "Pillow":
				point.y -= 0.24*exp(-4.0*(point.x*point.x+point.z*point.z))*maxf(point.y,0.0)
				point.y += 0.036*sin(24.0*point.x+point.z)*absf(point.z)
				point *= 1.0+0.027*exp(-70.0*lat*lat)
			point *= half_size
			if title == "Pillow":
				point = point.rotated(Vector3.UP,-0.095)
			st.set_uv(Vector2(point.x+point.y,point.z+point.y))
			st.add_vertex(center+point)
	_finish(root,st,64,32,mat,title)

static func _finish(root: Node3D, st: SurfaceTool, cols: int, rows: int, mat: Material, title: String) -> void:
	var stride := cols+1
	for j in range(rows):
		for i in range(cols):
			var k := j*stride+i
			for index in [k,k+1,k+stride,k+1,k+stride+1,k+stride]:
				st.add_index(index)
	st.generate_normals()
	var obj := MeshInstance3D.new()
	obj.name = title
	obj.mesh = st.commit()
	obj.material_override = mat
	root.add_child(obj)

static func _fabric(base: Color, striped: bool) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.roughness = 0.93
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var img := Image.create(128,128,false,Image.FORMAT_RGB8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	for y in range(128):
		for x in range(128):
			var c := base
			if striped:
				if y < 14 or y in [18,19,121,122]:
					c = Color("ebcaa5")
				elif y < 25 or y > 116:
					c = Color("622c49")
				if x % 64 < 3:
					c = c.lerp(Color("eac6ae"),0.42)
				if absi(x%32-16)+absi(y-70) < 7:
					c = Color("c47b75")
			var stitch := 0.044*cos(PI*0.5*(x+absi(y%8-4)))
			img.set_pixel(x,y,c*(1.0+stitch+rng.randf_range(-0.037,0.037)))
	img.generate_mipmaps()
	mat.albedo_texture = ImageTexture.create_from_image(img)
	mat.uv1_scale = Vector3(3.0,3.0,1.0) if striped else Vector3(5.0,5.0,1.0)
	return mat
