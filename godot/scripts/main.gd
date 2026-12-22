extends Node3D
# «ДОМ 7» — прототип от первого лица (Godot 4.8).
# Дом из dom_stalinka.glb, коллизии, лестницы (пандусы), ночь/туман/bloom, свет,
# звук (эмбиент, шаги, скрипы, гул ламп), записки (E), Клава-ключница (спрайт + диалоги),
# PS2-фильтр, HUD, авто-скриншоты и автотест ходьбы.

const GLB_PATH := "res://assets/house/dom_stalinka.glb"
const SHOT_DIR := "A:/neiro/kitai/game/art/godot"
const AUDIO_DIR := "res://assets/audio/"
const NOTE_TEX_DIR := "res://assets/textures/notes/"
const KLAVA_TEX := "res://assets/textures/klava_portrait.png"

# Цвета грехов по этажам (1..7): Гордыня, Зависть, Чревоугодие, Блуд, Гнев, Алчность, Уныние
const SIN_COLORS := [
	Color(0.72, 0.70, 1.00),
	Color(0.20, 0.80, 0.30),
	Color(0.95, 0.60, 0.15),
	Color(0.85, 0.10, 0.10),
	Color(1.00, 0.25, 0.06),
	Color(0.95, 0.68, 0.18),
	Color(0.85, 0.62, 0.25),
]

# Восстановление цветовых множителей материалов после экспорта в glTF
# (в Blender у материалов были Hue/Saturation value и умножение на оттенок — glTF их не переносит).
const MAT_TINTS := {
	"Двери_старое_дерево": Color(0.53, 0.43, 0.37),
	"Рамы_окон_облупившиеся": Color(0.78, 0.78, 0.78),
	"Фанера_заколоченных_окон": Color(1.0, 0.88, 0.72),
	"Лестница_бетон_тёмный": Color(0.70, 0.70, 0.70),
	"ГГ_Обои": Color(0.82, 0.82, 0.82),
	"ГГ_Бордюр_2000": Color(0.84, 0.84, 0.84),
	"ГГ_Доски_на_окнах": Color(0.95, 0.82, 0.68),
	"ГГ_Стол_ЛДСП": Color(0.95, 0.88, 0.80),
	"ГГ_Мебель_тёмная": Color(0.52, 0.52, 0.52),
	"ГГ_Плед": Color(0.88, 0.92, 0.86),
	"ГГ_Плакат": Color(0.95, 0.95, 0.95),
}
const NOTES_DATA := [
	{"tex": "note_01.png", "name": "ОБЪЯВЛЕНИЕ", "pos": Vector3(28.55, 1.52, 5.756), "rot": Vector3(0, 180, 0), "flat": false},
	{"tex": "note_02.png", "name": "ЗАПИСКА • 1 ЭТАЖ", "pos": Vector3(-21.42, 1.50, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_03.png", "name": "ЗАПИСКА НА СТОЛЕ", "pos": Vector3(-32.497, 17.306, 8.83), "rot": Vector3(-90, 0, 0), "flat": true},
	{"tex": "note_04.png", "name": "ЗАПИСКА • 2 ЭТАЖ", "pos": Vector3(-21.42, 4.80, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_05.png", "name": "ЗАПИСКА • 3 ЭТАЖ", "pos": Vector3(-21.42, 8.10, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_06.png", "name": "ЗАПИСКА • 4 ЭТАЖ", "pos": Vector3(-21.42, 11.40, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_07.png", "name": "ЗАПИСКА • 5 ЭТАЖ", "pos": Vector3(-21.42, 14.70, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_08.png", "name": "ЗАПИСКА • 6 ЭТАЖ", "pos": Vector3(-21.42, 18.00, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_09.png", "name": "ЗАПИСКА • 7 ЭТАЖ", "pos": Vector3(-21.42, 21.30, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	# листок «НЕ РАБОТАЕТ» на створке двери лифта (восточный и западный вестибюли)
	{"tex": "note_10_lift.png", "name": "ЛИФТ НЕ РАБОТАЕТ", "pos": Vector3(39.440, 1.53, 3.33), "rot": Vector3(0, 90, 0), "flat": false},
	{"tex": "note_10_lift.png", "name": "ЛИФТ НЕ РАБОТАЕТ", "pos": Vector3(-39.440, 1.53, 3.33), "rot": Vector3(0, -90, 0), "flat": false},
]

const KLAVA_DIALOGUE := [
	"Здравствуйте, новосёл! Вы получили ордер на квартиру № 77.",
	"Осталось всего семь испытаний — и квартира ваша. Правда-правда!",
	"Я Клава, ключница. Слежу за порядком и за вами. Ну, чтобы вы не свернули не туда.",
	"Начнём с вашего этажа. Гордыня. Вы ведь не считаете себя лучше других? ...Правда?",
	"Идите по коридору. Я буду ждать. Я всегда жду.",
]
const KLAVA_REPEAT := [
	"Не задерживайтесь. Вас ждут ещё шесть этажей.",
	"Записки? Читайте. Только не верьте всему, что там написано про меня.",
]

var player: CharacterBody3D
var houses: Node3D
var post_rect: ColorRect
var corridor_lights: Array = []
var _t := 0.0
var _auto := false
var _debug_ui := false

# --- UI / взаимодействие ---
var ui_open := false
var _ui_mode := ""                # "", "note", "dialog"
var note_root: Control
var note_rect: TextureRect
var dialog_root: Control
var dialog_text: Label
var dialog_name: Label
var dialog_portrait: TextureRect
var prompt_label: Label
var hint_label: Label
var title_label: Label
var notes: Array = []
var _cur_note_idx := -1
var _prompt_target: Dictionary = {}
var _dlg_lines: Array = []
var _dlg_idx := 0
var _dlg_chars := 0.0
var _dlg_active := false

# --- Клава ---
var klava_sprite: Sprite3D
var _klava_pos := Vector3(-33.0, 1.04, 0.22)
var _klava_triggered := false

# --- Звук ---
var snd: Dictionary = {}
var amb_in: AudioStreamPlayer
var amb_out: AudioStreamPlayer
var step_player: AudioStreamPlayer
var sfx_player: AudioStreamPlayer
var blip_player: AudioStreamPlayer
var _creak_timer := 9.0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	_build_world()
	_build_player()
	_build_notes()
	_build_klava()
	_build_overlay()
	_build_ui()
	_build_audio()
	if "--screenshot" in args:
		_auto = true
		_run_screenshot_tour()
	elif "--autotest" in args:
		_auto = true
		_run_autotest()


# ============================================================================ МИР
func _build_world() -> void:
	var packed: PackedScene = load(GLB_PATH)
	houses = packed.instantiate()
	add_child(houses)
	_tune_materials()
	var n_meshes := 0
	var n_skip := 0
	for node in houses.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi.mesh == null:
			continue
		if "Лестница" in mi.name:
			# видимые лестницы не даём в тримеш-коллизию: ходим по невидимым пандусам и площадкам
			n_skip += 1
			continue
		if "Коврик_у_двери" in mi.name or "Окурки" in mi.name:
			# тонкий коврик у двери ГГ и окурки на полу — без коллизии, чтобы не цепляться
			continue
		var tri := mi.mesh.create_trimesh_shape()
		if tri == null:
			continue
		var body := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		cs.shape = tri
		body.add_child(cs)
		mi.add_child(body)
		n_meshes += 1
	print("collision meshes: ", n_meshes, " (stair meshes skipped: ", n_skip, ")")
	_add_stair_ramps()
	_add_mid_landings()
	_setup_environment()
	_setup_lights()


func _tune_materials() -> void:
	# Возвращаем материалам цветовые множители из Blender (они теряются при экспорте в glTF).
	var seen := {}
	var n_tuned := 0
	for node in houses.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi.mesh == null:
			continue
		for si in range(mi.mesh.get_surface_count()):
			var m = mi.get_active_material(si)
			if m is StandardMaterial3D:
				var sm := m as StandardMaterial3D
				var nm: String = sm.resource_name
				if nm == "" or seen.has(nm):
					continue
				seen[nm] = true
				for key in MAT_TINTS.keys():
					if key in nm:
						sm.albedo_color = MAT_TINTS[key]
						n_tuned += 1
						break
				if "Район_панелька" in nm:
					# дальние панельки: лунная подсветка фасада самой текстурой (иначе чёрный силуэт с окнами-звёздами)
					sm.emission_enabled = true
					sm.emission = Color(0.55, 0.65, 0.95)
					sm.emission_energy_multiplier = 0.10
					sm.emission_texture = sm.albedo_texture
					n_tuned += 1
				elif "Район_окно_тёплый" in nm:
					sm.emission_energy_multiplier = 0.85
				elif "Район_окно_холодный" in nm:
					sm.emission_energy_multiplier = 0.75
	print("materials total: ", seen.size(), " tinted: ", n_tuned)


func _add_ramp(p_low: Vector3, p_high: Vector3, width: float, thick: float) -> void:
	# Невидимый пандус-коллайдер: верхняя грань проходит через отрезок p_low..p_high.
	var d := p_high - p_low
	var u := d.normalized()
	var n_up := (Vector3.UP - u * Vector3.UP.dot(u)).normalized()
	var z_axis := u.cross(n_up).normalized()
	var basis := Basis(u, n_up, z_axis)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(d.length() + 0.06, thick, width)
	cs.shape = box
	body.add_child(cs)
	body.transform = Transform3D(basis, (p_low + p_high) * 0.5 - n_up * (thick * 0.5))
	add_child(body)


func _add_stair_ramps() -> void:
	# Пандусы над ступенями обеих лестничных клеток (этажи 1..6), приподняты на 4.5 см над носами ступеней.
	# Западная клетка: x = -29.49 + u (u растёт вправо). Восточная: x = 29.49 - u (зеркально).
	# Полоса марша A: z=+0.715, марша B: z=-0.715.
	for f in range(6):
		var yb := float(f) * 3.3
		_add_ramp(Vector3(-44.49 + 4.0736, yb, 0.715), Vector3(-44.49 + 1.30, yb + 1.695, 0.715), 1.30, 0.12)
		_add_ramp(Vector3(-44.49 + 0.9564, yb + 1.65, -0.715), Vector3(-44.49 + 3.73, yb + 3.345, -0.715), 1.30, 0.12)
		_add_ramp(Vector3(44.49 - 4.0736, yb, 0.715), Vector3(44.49 - 1.30, yb + 1.695, 0.715), 1.30, 0.12)
		_add_ramp(Vector3(44.49 - 0.9564, yb + 1.65, -0.715), Vector3(44.49 - 3.73, yb + 3.345, -0.715), 1.30, 0.12)


func _add_mid_landings() -> void:
	# Невидимые коллизии промежуточных площадок (верх на yb+1.65) в обоих торцах.
	for f in range(6):
		var yb := float(f) * 3.3
		for cx in [-44.49 + 0.65, 44.49 - 0.65]:
			var body := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			var box := BoxShape3D.new()
			box.size = Vector3(1.30, 0.20, 3.0)
			cs.shape = box
			body.add_child(cs)
			body.position = Vector3(cx, yb + 1.55, 0.0)
			add_child(body)


func _setup_environment() -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.016, 0.022, 0.042)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.23, 0.28, 0.44)
	env.ambient_light_energy = 0.46
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.05
	env.glow_enabled = true
	env.glow_intensity = 0.72
	env.glow_strength = 1.0
	env.glow_bloom = 0.10
	env.glow_hdr_threshold = 0.95
	env.fog_enabled = true
	env.fog_light_color = Color(0.045, 0.068, 0.11)
	env.fog_density = 0.007
	env.fog_sky_affect = 0.0
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.08
	env.adjustment_saturation = 1.06
	we.environment = env
	add_child(we)


func _add_omni(pos: Vector3, color: Color, energy: float, rng: float, shadow := false, atten := 1.3) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.position = pos
	l.light_color = color
	l.light_energy = energy
	l.omni_range = rng
	l.omni_attenuation = atten
	l.shadow_enabled = shadow
	l.light_specular = 0.35
	add_child(l)
	return l


func _setup_lights() -> void:
	# Луна/сумерки: холодный свет с юго-востока (светит на южный и восточный фасады)
	var moon := DirectionalLight3D.new()
	moon.light_color = Color(0.62, 0.72, 1.0)
	moon.light_energy = 0.52
	moon.shadow_enabled = true
	moon.directional_shadow_max_distance = 90.0
	moon.light_specular = 0.25
	add_child(moon)
	moon.position = Vector3(0.0, 30.0, 0.0)
	moon.look_at(moon.position + Vector3(-0.47, -0.47, -0.67), Vector3.UP)

	# Уличные фонари (Blender: x, y, z=4.88 -> Godot: x, 4.88, -(y-1.23))
	for p in [Vector3(-1.0, 4.88, 14.43), Vector3(26.5, 4.88, 14.43), Vector3(-24.6, 4.88, 14.63), Vector3(45.0, 4.88, 21.23)]:
		_add_omni(p, Color(0.58, 0.72, 1.0), 8.5, 28.0, true, 1.15)

	# Лампы над подъездами (мягче, чтобы не засвечивать стену с номером этажа)
	for x in [-41.94, 41.94]:
		_add_omni(Vector3(x, 2.46, 10.32), Color(1.0, 0.58, 0.28), 2.2, 7.2, false, 1.3)

	# Магазин «ШЕСТЁРОЧКА»: тёпло-белый свет у входа и засветка вывески
	_add_omni(Vector3(53.6, 2.15, 15.0), Color(1.0, 0.86, 0.64), 6.0, 17.0, false, 1.25)
	_add_omni(Vector3(55.3, 3.95, 15.0), Color(1.0, 0.82, 0.45), 2.6, 15.0, false, 1.35)
	_add_omni(Vector3(55.2, 2.6, 19.6), Color(0.55, 0.85, 0.60), 1.4, 9.0, false, 1.4)   # отсвет от южной витрины

	# Свет в комнате ГГ на 6-м этаже (+16.5 м; Blender: x, y, z -> Godot: x, z+16.5, -y)
	_add_omni(Vector3(-33.727, 17.65, 8.62), Color(0.35, 0.58, 1.0), 1.95, 7.0, false, 1.45)  # монитор
	_add_omni(Vector3(-32.897, 17.52, 9.08), Color(0.25, 0.85, 0.50), 0.85, 4.6, false, 1.4)  # чат на втором экране
	_add_omni(Vector3(-33.377, 18.30, 9.00), Color(0.30, 0.42, 0.75), 0.55, 5.5, false, 1.3)  # щели в окнах
	_add_omni(Vector3(-31.427, 16.62, 5.15), Color(1.0, 0.55, 0.26), 0.5, 2.8, false, 1.4)    # щель под дверью
	_add_omni(Vector3(-33.177, 18.40, 7.10), Color(0.30, 0.42, 0.70), 0.5, 7.5, false, 1.3)    # отсвет

	# Тёплый свет в квартирах (лампы в прихожих/внутренних коридорах): данные из apartment_lights.json
	var light_path := "res://scripts/apartment_lights.json"
	if FileAccess.file_exists(light_path):
		var fj := FileAccess.open(light_path, FileAccess.READ)
		if fj != null:
			var jd = JSON.parse_string(fj.get_as_text())
			if typeof(jd) == TYPE_DICTIONARY and jd.has("lights"):
				for lp in jd["lights"]:
					_add_omni(Vector3(float(lp[0]), float(lp[1]), float(lp[2])), Color(1.0, 0.76, 0.50), 1.75, 9.5, false, 1.2)
			if typeof(jd) == TYPE_DICTIONARY and jd.has("room_lights"):
				# лампы в жилых комнатах квартир (включённые; тёплые/холодные)
				for rl in jd["room_lights"]:
					var cold: bool = int(rl[3]) == 1
					var rc := Color(0.72, 0.82, 1.0) if cold else Color(1.0, 0.78, 0.52)
					_add_omni(Vector3(float(rl[0]), float(rl[1]), float(rl[2])), rc, 1.15 if cold else 1.35, 7.0, false, 1.5)
	# Тусклый красный отсвет кабин лифтов 7-го этажа (точка прибытия)
	for lx in [-39.95, 39.95]:
		_add_omni(Vector3(lx, 21.05, 3.50), Color(1.0, 0.16, 0.10), 1.35, 6.5, false, 1.4)

	# Лампы в коридорах всех этажей (цвет с примесью греха этажа), с мерцанием
	var xs := [-27.0, -9.0, 9.0, 27.0]
	for f in range(7):
		var ybase := float(f) * 3.3 + 2.74
		var col: Color = Color(1.0, 0.78, 0.52).lerp(SIN_COLORS[f], 0.45)
		for x in xs:
			var l := _add_omni(Vector3(x, ybase, 0.0), col, 1.3, 9.5, false, 1.5)
			l.set_meta("base_energy", 1.3)
			l.set_meta("phase", float(f) * 1.7 + float(x) * 0.13)
			corridor_lights.append(l)


# ============================================================================ ИГРОК
func _build_player() -> void:
	player = CharacterBody3D.new()
	player.name = "Player"
	player.set_script(load("res://scripts/player.gd"))
	add_child(player)
	player.game = self
	player.place_eye(Vector3(8.0, 1.72, 28.0), Vector3(-1.5, 9.5, 0.0))
	player.stepped.connect(_on_step)


# ============================================================================ ЗАПИСКИ
func _build_notes() -> void:
	for i in range(NOTES_DATA.size()):
		var nd: Dictionary = NOTES_DATA[i]
		var mi := MeshInstance3D.new()
		var qm := QuadMesh.new()
		if str(nd["tex"]) == "note_10_lift.png":
			qm.size = Vector2(0.27, 0.375)      # листок «НЕ РАБОТАЕТ» на двери лифта — покрупнее (А3)
		elif bool(nd["flat"]):
			qm.size = Vector2(0.16, 0.225)
		else:
			qm.size = Vector2(0.21, 0.295)
		mi.mesh = qm
		var mat := StandardMaterial3D.new()
		var tp: String = NOTE_TEX_DIR + str(nd["tex"])
		if ResourceLoader.exists(tp):
			mat.albedo_texture = load(tp)
		# лёгкое самосвечение, чтобы бумага читалась в темноте
		mat.emission_enabled = true
		mat.emission = Color(0.55, 0.52, 0.44)
		mat.emission_energy_multiplier = 0.09 if str(nd["tex"]) == "note_10_lift.png" else 0.22
		mat.roughness = 0.9
		mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mi.material_override = mat
		mi.position = nd["pos"]
		mi.rotation_degrees = nd["rot"]
		add_child(mi)
		notes.append({"node": mi, "name": nd["name"], "pos": nd["pos"], "read": false})


# ============================================================================ КЛАВА
func _build_klava() -> void:
	if not ResourceLoader.exists(KLAVA_TEX):
		return
	klava_sprite = Sprite3D.new()
	klava_sprite.texture = load(KLAVA_TEX)
	klava_sprite.pixel_size = 0.0025
	klava_sprite.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	klava_sprite.shaded = false
	klava_sprite.double_sided = true
	klava_sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	klava_sprite.position = _klava_pos
	klava_sprite.modulate = Color(1.0, 0.97, 0.95, 0.94)
	add_child(klava_sprite)


# ============================================================================ HUD / UI
func _label(parent: Node, text: String, pos: Vector2, sz: Vector2, fsize: int, color: Color, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.size = sz
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("font_size", fsize)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", Color(0.0, 0.0, 0.0, 0.85))
	l.add_theme_constant_override("outline_size", 3)
	l.horizontal_alignment = align
	parent.add_child(l)
	return l


func _build_overlay() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 5
	add_child(layer)

	post_rect = ColorRect.new()
	post_rect.anchor_left = 0.0
	post_rect.anchor_top = 0.0
	post_rect.anchor_right = 1.0
	post_rect.anchor_bottom = 1.0
	post_rect.offset_left = 0.0
	post_rect.offset_top = 0.0
	post_rect.offset_right = 0.0
	post_rect.offset_bottom = 0.0
	post_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := ShaderMaterial.new()
	sh.shader = load("res://scripts/postfx.gdshader")
	sh.set_shader_parameter("res", Vector2(854.0, 480.0))
	post_rect.material = sh
	layer.add_child(post_rect)

	var cross := ColorRect.new()
	cross.color = Color(0.95, 0.95, 0.9, 0.5)
	cross.position = Vector2(426.0, 239.0)
	cross.size = Vector2(2.0, 2.0)
	cross.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(cross)

	title_label = _label(layer, "ДОМ 7  •  прототип", Vector2(10, 6), Vector2(300, 16), 11, Color(0.86, 0.82, 0.74, 0.5))
	hint_label = _label(layer, "WASD — идти  •  Shift — бежать  •  F — фонарик  •  E — взаимодействие  •  V — фильтр  •  Esc — курсор",
		Vector2(10, 460), Vector2(834, 16), 11, Color(0.86, 0.84, 0.78, 0.72))
	prompt_label = _label(layer, "", Vector2(127, 430), Vector2(600, 20), 14, Color(1.0, 0.88, 0.60, 0.96), HORIZONTAL_ALIGNMENT_CENTER)
	prompt_label.visible = false
	title_label.visible = true
	hint_label.visible = true


func _set_hud_visible(v: bool) -> void:
	if hint_label != null:
		hint_label.visible = v
	if title_label != null:
		title_label.visible = v
	if not v and prompt_label != null:
		prompt_label.visible = false


func _build_ui() -> void:
	# --- окно записки ---
	var nl := CanvasLayer.new()
	nl.layer = 10
	add_child(nl)
	note_root = Control.new()
	note_root.anchor_right = 1.0
	note_root.anchor_bottom = 1.0
	note_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	note_root.visible = false
	nl.add_child(note_root)
	var dim := ColorRect.new()
	dim.anchor_right = 1.0
	dim.anchor_bottom = 1.0
	dim.color = Color(0.0, 0.0, 0.0, 0.68)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	note_root.add_child(dim)
	note_rect = TextureRect.new()
	note_rect.position = Vector2(265, 6)
	note_rect.size = Vector2(324, 456)
	note_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	note_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	note_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	note_root.add_child(note_rect)
	_label(note_root, "E / Esc — убрать записку", Vector2(0, 462), Vector2(854, 16), 11, Color(0.88, 0.84, 0.76, 0.8), HORIZONTAL_ALIGNMENT_CENTER)

	# --- диалог с Клавой ---
	var dl := CanvasLayer.new()
	dl.layer = 10
	add_child(dl)
	dialog_root = Control.new()
	dialog_root.anchor_right = 1.0
	dialog_root.anchor_bottom = 1.0
	dialog_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dialog_root.visible = false
	dl.add_child(dialog_root)
	var panel := ColorRect.new()
	panel.position = Vector2(0, 306)
	panel.size = Vector2(854, 174)
	panel.color = Color(0.025, 0.03, 0.05, 0.90)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dialog_root.add_child(panel)
	var topline := ColorRect.new()
	topline.position = Vector2(0, 304)
	topline.size = Vector2(854, 2)
	topline.color = Color(0.78, 0.64, 0.34, 0.85)
	topline.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dialog_root.add_child(topline)
	dialog_portrait = TextureRect.new()
	dialog_portrait.position = Vector2(18, 286)
	dialog_portrait.size = Vector2(150, 190)
	dialog_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	dialog_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	dialog_portrait.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if ResourceLoader.exists(KLAVA_TEX):
		dialog_portrait.texture = load(KLAVA_TEX)
	dialog_root.add_child(dialog_portrait)
	dialog_name = _label(dialog_root, "КЛАВА  •  КЛЮЧНИЦА", Vector2(186, 320), Vector2(400, 18), 14, Color(0.96, 0.82, 0.52, 0.96))
	dialog_text = _label(dialog_root, "", Vector2(186, 346), Vector2(646, 92), 16, Color(0.94, 0.93, 0.88, 0.98))
	dialog_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_label(dialog_root, "E / Пробел — далее", Vector2(650, 452), Vector2(190, 16), 11, Color(0.82, 0.78, 0.70, 0.75), HORIZONTAL_ALIGNMENT_RIGHT)


# ============================================================================ ЗВУК
func _loop2d(nm: String, vol: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	add_child(p)
	if snd.has(nm):
		p.stream = snd[nm]
	p.volume_db = vol
	p.play()
	p.finished.connect(func() -> void:
		if p.stream != null:
			p.play())
	return p


func _loop3d(nm: String, pos: Vector3, vol: float, maxd: float) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	add_child(p)
	if snd.has(nm):
		p.stream = snd[nm]
	p.position = pos
	p.volume_db = vol
	p.max_distance = maxd
	p.unit_size = 1.6
	p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	p.play()
	p.finished.connect(func() -> void:
		if p.stream != null:
			p.play())
	return p


func _build_audio() -> void:
	for nm in ["step_1", "step_2", "step_3", "step_4", "creak_1", "creak_2", "creak_3", "paper",
			"bang_1", "bang_2", "glitch", "blip", "hum_loop", "amb_interior_loop", "amb_exterior_loop"]:
		var path: String = AUDIO_DIR + nm + ".wav"
		if ResourceLoader.exists(path):
			snd[nm] = load(path)
	step_player = AudioStreamPlayer.new()
	add_child(step_player)
	sfx_player = AudioStreamPlayer.new()
	add_child(sfx_player)
	blip_player = AudioStreamPlayer.new()
	add_child(blip_player)
	amb_in = _loop2d("amb_interior_loop", -55.0)
	amb_out = _loop2d("amb_exterior_loop", -10.0)
	# гул ламп: уличные фонари и по две коридорные лампы на этаж
	for lp in [Vector3(-1.0, 4.7, 12.4), Vector3(26.5, 4.7, 12.4)]:
		_loop3d("hum_loop", lp, -15.0, 16.0)
	for f in range(7):
		for x in [-15.0, 9.0]:
			_loop3d("hum_loop", Vector3(x, float(f) * 3.3 + 2.82, 0.0), -13.0, 8.0)


func _play_sfx(nm: String, vol_db: float = -10.0, pitch: float = 1.0) -> void:
	if not snd.has(nm):
		return
	sfx_player.stream = snd[nm]
	sfx_player.volume_db = vol_db
	sfx_player.pitch_scale = pitch
	sfx_player.play()


func _on_step(run: bool) -> void:
	if snd.is_empty() or ui_open:
		return
	var nm := "step_%d" % randi_range(1, 4)
	if not snd.has(nm):
		return
	step_player.stream = snd[nm]
	step_player.volume_db = -5.0 if run else -10.0
	step_player.pitch_scale = randf_range(0.9, 1.1)
	step_player.play()


func _is_indoor() -> bool:
	var gp: Vector3 = player.global_position
	return abs(gp.x) < 30.0 and abs(gp.z) < 6.3 and gp.y > -0.5


# ============================================================================ ВЗАИМОДЕЙСТВИЕ / UI-ЛОГИКА
func _open_note(idx: int) -> void:
	if idx < 0 or idx >= notes.size():
		return
	ui_open = true
	_ui_mode = "note"
	_cur_note_idx = idx
	notes[idx]["read"] = true
	var tp: String = NOTE_TEX_DIR + str(NOTES_DATA[idx]["tex"])
	if ResourceLoader.exists(tp):
		note_rect.texture = load(tp)
	note_root.visible = true
	prompt_label.visible = false
	_set_hud_visible(false)
	_play_sfx("paper", -6.0, randf_range(0.92, 1.08))


func _close_note() -> void:
	note_root.visible = false
	_cur_note_idx = -1
	ui_open = false
	_ui_mode = ""
	_set_hud_visible(true)
	_play_sfx("paper", -15.0, 1.05)


func _start_dialogue(lines: Array) -> void:
	ui_open = true
	_ui_mode = "dialog"
	_dlg_active = true
	_dlg_lines = lines.duplicate()
	_dlg_idx = 0
	_dlg_chars = 0.0
	dialog_root.visible = true
	prompt_label.visible = false
	_set_hud_visible(false)
	dialog_text.text = ""
	_play_sfx("glitch", -16.0, 1.0)


func _process_dialogue(delta: float) -> void:
	if not _dlg_active or _dlg_idx < 0 or _dlg_idx >= _dlg_lines.size():
		return
	var line: String = str(_dlg_lines[_dlg_idx])
	var total: int = line.length()
	if _dlg_chars < float(total):
		var prev_i: int = int(_dlg_chars)
		_dlg_chars = min(float(total), _dlg_chars + delta * 42.0 + (1000.0 if _auto else 0.0))
		var now_i: int = int(_dlg_chars)
		if now_i > prev_i:
			dialog_text.text = line.substr(0, now_i)
			if (now_i / 2) != (prev_i / 2):
				if snd.has("blip"):
					blip_player.stream = snd["blip"]
					blip_player.volume_db = -18.0
					blip_player.pitch_scale = randf_range(0.92, 1.08)
					blip_player.play()
	else:
		dialog_text.text = line


func _dialog_advance() -> void:
	if _ui_mode != "dialog" or _dlg_idx >= _dlg_lines.size():
		return
	var line: String = str(_dlg_lines[_dlg_idx])
	if _dlg_chars < float(line.length()):
		_dlg_chars = float(line.length())
		dialog_text.text = line
		return
	_dlg_idx += 1
	if _dlg_idx >= _dlg_lines.size():
		_close_dialogue()
	else:
		_dlg_chars = 0.0
		dialog_text.text = ""
		if snd.has("blip"):
			blip_player.stream = snd["blip"]
			blip_player.volume_db = -13.0
			blip_player.pitch_scale = 1.04
			blip_player.play()


func _close_dialogue() -> void:
	dialog_root.visible = false
	_dlg_active = false
	_ui_mode = ""
	ui_open = false
	_set_hud_visible(true)
	_play_sfx("glitch", -20.0, 1.15)


func _los_clear(eye: Vector3, target: Vector3, dist: float) -> bool:
	var space := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(eye, target)
	q.exclude = [player.get_rid()]
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		return true
	var hp: Vector3 = hit["position"]
	return hp.distance_to(eye) >= dist - 0.45


func _find_target() -> Dictionary:
	var cam: Camera3D = player.camera
	var eye: Vector3 = cam.global_position
	var fwd: Vector3 = -cam.global_transform.basis.z
	var best: Dictionary = {}
	var best_d := 3.0
	for i in range(notes.size()):
		var np: Vector3 = notes[i]["pos"]
		var d: Vector3 = np - eye
		var dist: float = d.length()
		if dist > 2.6 or dist < 0.05:
			continue
		if fwd.dot(d / dist) < 0.93:
			continue
		if not _los_clear(eye, np, dist):
			continue
		if dist < best_d:
			best_d = dist
			best = {"kind": "note", "idx": i}
	if klava_sprite != null:
		var kp: Vector3 = klava_sprite.global_position
		var kd: Vector3 = kp - eye
		var kdist: float = kd.length()
		if kdist > 0.2 and kdist <= 3.6 and fwd.dot(kd / kdist) >= 0.90 and _los_clear(eye, kp, kdist):
			if kdist < best_d:
				best_d = kdist
				best = {"kind": "klava", "idx": -1}
	return best


func _update_prompt() -> void:
	if ui_open:
		prompt_label.visible = false
		_prompt_target = {}
		return
	_prompt_target = _find_target()
	if _prompt_target.is_empty():
		prompt_label.visible = false
	else:
		if str(_prompt_target["kind"]) == "note":
			prompt_label.text = "[ E ]   Прочитать: " + str(notes[int(_prompt_target["idx"])]["name"])
		else:
			prompt_label.text = "[ E ]   Поговорить: КЛАВА"
		prompt_label.visible = true


func _try_interact() -> void:
	if _prompt_target.is_empty():
		return
	if str(_prompt_target["kind"]) == "note":
		_open_note(int(_prompt_target["idx"]))
	elif str(_prompt_target["kind"]) == "klava":
		_start_dialogue(KLAVA_REPEAT)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		var key := (event as InputEventKey).keycode
		if _ui_mode == "note":
			if key == KEY_E or key == KEY_ESCAPE or key == KEY_SPACE:
				_close_note()
			get_viewport().set_input_as_handled()
		elif _ui_mode == "dialog":
			if key == KEY_E or key == KEY_SPACE or key == KEY_ENTER:
				_dialog_advance()
			get_viewport().set_input_as_handled()
		else:
			if key == KEY_V:
				post_rect.visible = not post_rect.visible
			elif key == KEY_E:
				_try_interact()


func _process(delta: float) -> void:
	_t += delta
	# лампы коридоров: мерцание
	for l in corridor_lights:
		var base: float = l.get_meta("base_energy")
		var ph: float = l.get_meta("phase")
		var f := 0.86 + 0.09 * sin(_t * 2.1 + ph) + 0.05 * sin(_t * 15.0 + ph * 3.0)
		if sin(_t * 0.7 + ph * 5.0) > 0.985:
			f *= 0.5
		l.light_energy = base * f
	# Клава: лёгкое парение и «глитч» спрайта
	if klava_sprite != null:
		var bob := sin(_t * 1.6) * 0.025
		klava_sprite.position = Vector3(_klava_pos.x, _klava_pos.y + bob, _klava_pos.z)
		var a := 0.94
		if fmod(_t, 3.7) > 3.55:
			a = 0.55
		klava_sprite.modulate = Color(1.0, 0.97, 0.95, a)
	# звук: плавное переключение эмбиента улица/дом
	var ind := _is_indoor()
	if amb_in != null and amb_out != null:
		amb_in.volume_db = move_toward(amb_in.volume_db, -9.0 if ind else -55.0, delta * 22.0)
		amb_out.volume_db = move_toward(amb_out.volume_db, -55.0 if ind else -10.0, delta * 22.0)
	# случайные скрипы и дальние удары
	_creak_timer -= delta
	if _creak_timer <= 0.0:
		_creak_timer = randf_range(8.0, 18.0)
		if ind:
			_play_sfx("creak_%d" % randi_range(1, 3), randf_range(-22.0, -14.0), randf_range(0.85, 1.12))
		else:
			_play_sfx("bang_%d" % randi_range(1, 2), randf_range(-21.0, -13.0), randf_range(0.8, 1.05))
	# диалог (печатающийся текст)
	_process_dialogue(delta)
	# подсказка взаимодействия
	_update_prompt()
	# Клава окликает при первом входе в коридор 1-го этажа
	if not _klava_triggered and not _auto and not ui_open and klava_sprite != null:
		var gp: Vector3 = player.global_position
		if gp.y > 0.1 and gp.y < 2.2 and abs(gp.z) < 0.95 and gp.x > -39.0 and gp.x < 39.0:
			if Vector2(gp.x - _klava_pos.x, gp.z - _klava_pos.z).length() < 10.0:
				_klava_triggered = true
				_start_dialogue(KLAVA_DIALOGUE)


# ============================================================================ СЛУЖЕБНОЕ: СКРИНШОТЫ И АВТОТЕСТ
func _wait_frames(n: int) -> void:
	for i in range(n):
		await get_tree().process_frame


func _capture(shot_name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var path := SHOT_DIR + "/" + shot_name
	var err := img.save_png(path)
	print("SHOT ", path, " err=", err, " size=", img.get_size())


func _take(shot_name: String, eye: Vector3, target: Vector3, flash: bool) -> void:
	player.place_eye(eye, target)
	player.flashlight.visible = flash
	await _wait_frames(10)
	await _capture(shot_name)


func _run_screenshot_tour() -> void:
	DirAccess.make_dir_recursive_absolute(SHOT_DIR)
	player.set_physics_process(false)
	_auto = true
	await _wait_frames(40)
	# 1. двор, вид на дом (новый большой корпус 90×20)
	await _take("01_dvor.png", Vector3(10.0, 2.0, 31.0), Vector3(-2.0, 10.5, 0.0), false)
	# 2. подъезд снаружи (восточный)
	await _take("02_podezd.png", Vector3(39.2, 1.78, 16.2), Vector3(41.94, 2.2, 10.0), false)
	# 3. фасад у восточного подъезда: граффити «ЦОЙ ЖИВ»
	await _take("03_fasade_graffiti.png", Vector3(42.1, 1.72, 14.6), Vector3(43.55, 1.55, 10.0), false)
	# 4. вестибюль: лифт без таблички сверху, граффити рядом, электрощиток
	await _take("04_vestibul_lift.png", Vector3(41.6, 1.62, 2.1), Vector3(39.44, 1.42, 3.75), true)
	# 5. листок «НЕ РАБОТАЕТ» на двери лифта (крупно, фонарик приглушён)
	player.flashlight.light_energy = 3.0
	await _take("05_lift_paper.png", Vector3(41.02, 1.58, 2.92), Vector3(39.44, 1.50, 3.36), true)
	player.flashlight.light_energy = 7.5
	# 6. вестибюль: почтовые ящики на южной стене
	await _take("06_vestibul_mail.png", Vector3(40.3, 1.62, 7.2), Vector3(40.3, 1.34, 9.49), true)
	# 7. коридор 1-го этажа (с фонариком): Клава, записка, граффити, бутылка
	await _take("07_koridor1.png", Vector3(-37.8, 1.62, 0.0), Vector3(10.0, 1.52, 0.0), true)
	# 8. Клава в коридоре + диалог
	player.place_eye(Vector3(-29.8, 1.62, 0.10), Vector3(-33.0, 1.10, 0.22))
	player.flashlight.visible = true
	await _wait_frames(6)
	_start_dialogue(KLAVA_DIALOGUE)
	_dlg_idx = 0
	await _wait_frames(14)
	await _capture("08_klava_dialog.png")
	_close_dialogue()
	# 9. записка (открытый лист)
	_open_note(1)
	await _wait_frames(8)
	await _capture("09_zapiska.png")
	_close_note()
	# 10. пожарный щит в коридоре 1-го этажа (свободный пролёт северной стены)
	await _take("10_pozharnyy_shchit.png", Vector3(11.5, 1.62, 0.10), Vector3(14.82, 1.50, -0.93), true)
	# 11. граффити «ВЫХОДА НЕТ» на южной стене коридора 1-го этажа
	await _take("11_graffiti_koridor.png", Vector3(24.2, 1.62, -0.05), Vector3(27.18, 1.90, 0.993), true)
	# 12. порог комнаты ГГ (6-й этаж)
	await _take("12_dver_gg.png", Vector3(-31.427, 18.12, 4.25), Vector3(-31.427, 17.95, 5.30), false)
	# 13. комната ГГ — вид от двери
	await _take("13_komnata.png", Vector3(-31.357, 18.12, 5.42), Vector3(-33.557, 17.54, 8.00), false)
	# 14. комната ГГ — угол (шкаф, полка, кровать)
	await _take("14_komnata_ugol.png", Vector3(-34.457, 18.12, 8.12), Vector3(-32.427, 17.62, 6.15), false)
	# 15. коридор 4-го этажа (с фонариком, видна записка на стене)
	await _take("15_koridor4.png", Vector3(-35.5, 11.52, 0.0), Vector3(10.0, 11.42, 0.0), true)
	# 16. лестница, западная клетка 1-го этажа
	await _take("16_lestnica.png", Vector3(-37.4, 1.68, 0.12), Vector3(-43.8, 1.30, 0.25), true)
	# 17. лестничная клетка 2-го этажа: номер этажа на стене, перила, хлам на площадке
	player.flashlight.light_energy = 3.2
	await _take("17_lestnica_2etazh.png", Vector3(-42.0, 4.92, -2.55), Vector3(-39.42, 5.30, -2.15), true)
	# 18. коридор 2-го этажа: табличка с номером квартиры у двери (крупно)
	await _take("18_koridor2_nomera.png", Vector3(-20.45, 4.88, -0.25), Vector3(-20.97, 4.86, -0.99), true)
	# 19. мусоропровод в лестничной клетке 2-го этажа
	player.flashlight.light_energy = 4.5
	await _take("19_musoroprovod.png", Vector3(-41.15, 4.92, 3.25), Vector3(-44.35, 4.60, 4.65), true)
	# 20. радиатор и бутылки на подоконнике торцевого окна (лестничная клетка 3-го этажа)
	await _take("20_radiator_okno.png", Vector3(-42.15, 8.22, -1.55), Vector3(-44.35, 7.55, -2.90), true)
	# 21. район: двор целиком
	await _take("21_dvor_rayon.png", Vector3(30.0, 2.8, 17.0), Vector3(-8.0, 0.8, 25.0), false)
	# 22. магазин «ШЕСТЁРОЧКА» (камера за калиткой, со стороны парковки)
	await _take("22_shesterochka.png", Vector3(50.2, 2.4, 14.8), Vector3(56.0, 2.6, 14.8), false)
	# 23. ларёк «ПИВО» у западного подъезда
	player.flashlight.light_energy = 5.5
	await _take("23_kiosk_pivo.png", Vector3(-16.2, 2.05, 11.9), Vector3(-20.25, 1.30, 14.3), true)
	# 24. мусорная площадка у южного выезда
	await _take("24_musorka.png", Vector3(16.0, 2.1, 20.4), Vector3(25.3, 0.7, 22.4), true)
	# 25. детская площадка в глубине двора
	await _take("25_ploshchadka.png", Vector3(2.0, 2.1, 13.0), Vector3(9.0, 0.7, 17.5), true)
	# 26. гаражи вдоль юго-западного забора и разобранная машина
	await _take("26_garazhi.png", Vector3(-9.0, 2.1, 15.0), Vector3(-27.5, 1.2, 21.2), true)
	player.flashlight.light_energy = 7.5
	# 27. вид через дорогу: панельки спального района
	await _take("27_panelki.png", Vector3(-3.0, 2.6, 17.5), Vector3(6.0, 8.0, 54.0), false)
	# 28. путь к магазину: калитка в восточном заборе, за ней — огни «ШЕСТЁРОЧКИ»
	await _take("28_put_k_magazinu.png", Vector3(42.0, 2.0, 15.8), Vector3(56.0, 2.2, 15.2), false)
	# 29. лифт 7-го этажа: створки разъехались, тёмная кабина с красным отсветом (точка прибытия)
	await _take("29_lift_7etazh.png", Vector3(41.6, 21.42, 2.1), Vector3(39.44, 21.22, 3.75), false)
	# 30. 6-й этаж: «666» на стене коридора рядом с дверью квартиры ГГ
	player.flashlight.light_energy = 5.0
	await _take("30_666_koridor.png", Vector3(-36.0, 18.12, 0.15), Vector3(-33.5, 18.42, 0.993), true)
	# 31. 6-й этаж: «6» + приписанное «66» на стене лестничной клетки
	player.flashlight.light_energy = 3.2
	await _take("31_666_lestnica.png", Vector3(41.6, 18.12, -2.25), Vector3(39.42, 18.62, -2.45), true)
	# 32. 6-й этаж: лифт ГГ — красное «66» на панели вызова
	player.flashlight.light_energy = 5.0
	await _take("32_lift_6etazh.png", Vector3(41.6, 18.12, 2.1), Vector3(39.44, 17.88, 3.55), true)
	# 33. 6-й этаж: дверь квартиры ГГ с табличкой «77»
	player.flashlight.light_energy = 3.0
	await _take("33_dver_77.png", Vector3(-37.85, 18.12, -0.45), Vector3(-38.63, 18.03, 0.99), true)
	player.flashlight.light_energy = 7.5
	# 34-36. квартиры (интерьеры по архетипам)
	await _take("34_kvartira_T1_zhityo.png", Vector3(-37.56, 1.62, -5.73), Vector3(-37.01, 1.00, -8.78), false)
	await _take("35_kvartira_T4_komnata.png", Vector3(-26.747, 1.62, -6.13), Vector3(-26.247, 1.00, -8.88), false)
	await _take("36_kvartira_GG_vtoraya.png", Vector3(-37.56, 18.12, 6.13), Vector3(-37.01, 17.52, 8.88), false)
	get_tree().quit()


func _wait_secs(sec: float) -> void:
	var t := 0.0
	while t < sec:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _run_autotest() -> void:
	_auto = true
	await _wait_secs(0.5)
	# T1: вход через восточный подъезд (крыльцо, ступени, проём)
	player.place_eye(Vector3(41.94, 1.19, 14.3), Vector3(41.94, 1.0, 10.3))
	await _wait_secs(0.4)
	var p0: Vector3 = player.global_position
	player.fake_move = Vector2(0, -1)
	await _wait_secs(3.0)
	player.fake_move = Vector2.ZERO
	var p1: Vector3 = player.global_position
	print("TEST entry end=", p1, " feet_y=", snappedf(p1.y - 0.9, 0.01), " dz=", snappedf(p1.z - p0.z, 0.01), " floor=", player.is_on_floor())
	# T2: коридор 1-го этажа
	player.place_eye(Vector3(-38.3, 1.62, 0.0), Vector3(10.0, 1.52, 0.0))
	await _wait_secs(0.3)
	player.fake_move = Vector2(0, -1)
	await _wait_secs(1.5)
	player.fake_move = Vector2.ZERO
	var p2: Vector3 = player.global_position
	print("TEST corridor end=", p2, " feet_y=", snappedf(p2.y - 0.9, 0.01), " dx=", snappedf(p2.x + 38.3, 0.01))
	# T3: западная лестница, марш A вверх до промежуточной площадки
	player.place_eye(Vector3(-39.9, 1.62, 0.7), Vector3(-44.0, 1.62, 0.7))
	await _wait_secs(0.3)
	player.fake_move = Vector2(0, -1)
	await _wait_secs(3.0)
	player.fake_move = Vector2.ZERO
	var p3: Vector3 = player.global_position
	print("TEST stairsA_west end=", p3, " feet_y=", snappedf(p3.y - 0.9, 0.01))
	# T4: разворот, сместиться в полосу марша B и подняться на 2-й этаж
	player.yaw = -PI * 0.5
	player.rotation.y = player.yaw
	player.fake_move = Vector2(-1, 0)
	await _wait_secs(0.45)
	player.fake_move = Vector2(0, -1)
	await _wait_secs(4.0)
	player.fake_move = Vector2.ZERO
	var p4: Vector3 = player.global_position
	print("TEST stairsB_west_floor2 end=", p4, " feet_y=", snappedf(p4.y - 0.9, 0.01), " floor=", player.is_on_floor())
	# T5: с коридора 6-го этажа в прихожую квартиры ГГ (77) через открытую дверь
	player.place_eye(Vector3(-37.985, 18.12, 0.2), Vector3(-37.985, 17.95, 3.0))
	await _wait_secs(0.3)
	player.fake_move = Vector2(0, -1)
	await _wait_secs(1.6)
	player.fake_move = Vector2.ZERO
	var p5: Vector3 = player.global_position
	print("TEST gg_apartment end=", p5, " feet_y=", snappedf(p5.y - 0.9, 0.01), " z=", snappedf(p5.z, 0.01))
	# T6: восточная (зеркальная) лестница: марш A -> площадка -> марш B -> коридор 2-го этажа
	player.place_eye(Vector3(40.05, 1.62, 0.7), Vector3(44.0, 1.62, 0.7))
	await _wait_secs(0.3)
	player.fake_move = Vector2(0, -1)
	await _wait_secs(3.0)
	player.fake_move = Vector2.ZERO
	var p6a: Vector3 = player.global_position
	print("TEST stairsA_east end=", p6a, " feet_y=", snappedf(p6a.y - 0.9, 0.01))
	player.yaw = PI * 0.5
	player.rotation.y = player.yaw
	player.fake_move = Vector2(1, 0)
	await _wait_secs(0.45)
	player.fake_move = Vector2(0, -1)
	await _wait_secs(4.0)
	player.fake_move = Vector2.ZERO
	var p6b: Vector3 = player.global_position
	print("TEST stairsB_east_floor2 end=", p6b, " feet_y=", snappedf(p6b.y - 0.9, 0.01), " floor=", player.is_on_floor())
	get_tree().quit()
