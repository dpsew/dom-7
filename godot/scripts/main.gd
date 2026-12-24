extends Node3D
# «ДОМ 7» — прототип от первого лица (Godot 4.8).
# Дом из dom_stalinka.glb, коллизии, лестницы (пандусы), HD-картинка (720p, ACES, bloom, SSAO, туман), свет,
# звук (эмбиент, шаги, скрипы, гул ламп), записки (E), NPC района (спрайты + диалоги),
# кинофильтр, HUD, авто-скриншоты и автотест ходьбы.

const GLB_PATH := "res://assets/house/dom_stalinka.glb"
const SHOT_DIR := "A:/neiro/kitai/game/art/godot"
const AUDIO_DIR := "res://assets/audio/"
const NOTE_TEX_DIR := "res://assets/textures/notes/"
const NPC_TEX_DIR := "res://assets/textures/"
const SPILL_TEX := "res://assets/textures/door_spill.png"
var SAVE_PATH := "user://dom7_room77_autotest.json" if "--autotest" in OS.get_cmdline_user_args() else "user://dom7_save.json"
const SETTINGS_PATH := "user://dom7_settings.json"
# Старт игры: комната ГГ (кв. 77, 6-й этаж, подъезд 1) — за компьютером, взгляд на мониторы
const START_EYE := Vector3(-29.964, 18.15, 7.32)
const START_TARGET := Vector3(-30.104, 17.60, 9.06)
const INTRO_TIME := 8.0
# 5 подъездов: кабины лестниц (CORES), лифт в восточной стене каждой кабины (дверь смотрит на запад, в кабину)
const N_CORES := 5
const CORE_X0S := [-44.49, -26.694, -8.898, 8.898, 26.694]
const WING_X0S := [-39.01, -21.214, -3.418, 14.378, 32.174]
const WING_X1S := [-27.074, -9.278, 8.518, 26.314, 44.49]
const ENTR_XS := [-41.94, -24.144, -6.348, 11.448, 29.244]
const LIFT_WALLS := ENTR_XS
const LIFT_ZC := -4.72

const LIFT_FLOOR_H := 3.3
const LIFT_DOOR_W := 0.49
const LIFT_DOOR_H := 2.12
const LIFT_NOTE_BASE := 9      # первая записка «ЛИФТ РАБОТАЕТ» в NOTES_DATA (9..13 — по одной на подъезд)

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
	# объявление в вестибюле подъезда 1 (на стене у лифта, северная часть кабины)
	{"tex": "note_01.png", "name": "ОБЪЯВЛЕНИЕ", "pos": Vector3(-39.396, 1.52, -5.2), "rot": Vector3(0, -90, 0), "flat": false},
	# записка в коридоре 1-го этажа (крыло 0, северная стена)
	{"tex": "note_02.png", "name": "ЗАПИСКА • 1 ЭТАЖ", "pos": Vector3(-33.71, 1.50, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_03.png", "name": "ЗАПИСКА НА СТОЛЕ", "pos": Vector3(-29.161, 17.306, 8.83), "rot": Vector3(-90, 0, 0), "flat": true},
	# записки на этажах 2–7 (коридор крыла 1, северная стена)
	{"tex": "note_04.png", "name": "ЗАПИСКА • 2 ЭТАЖ", "pos": Vector3(-15.914, 4.80, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_05.png", "name": "ЗАПИСКА • 3 ЭТАЖ", "pos": Vector3(-15.914, 8.10, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_06.png", "name": "ЗАПИСКА • 4 ЭТАЖ", "pos": Vector3(-15.914, 11.40, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_07.png", "name": "ЗАПИСКА • 5 ЭТАЖ", "pos": Vector3(-15.914, 14.70, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_08.png", "name": "ЗАПИСКА • 6 ЭТАЖ", "pos": Vector3(-15.914, 18.00, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	{"tex": "note_09.png", "name": "ЗАПИСКА • 7 ЭТАЖ", "pos": Vector3(-15.914, 21.30, -0.993), "rot": Vector3(0, 0, 0), "flat": false},
	# листки «ЛИФТ РАБОТАЕТ» на створках дверей лифтов всех 5 подъездов
	{"tex": "note_10_lift.png", "name": "ЛИФТ РАБОТАЕТ", "pos": Vector3(-39.357, 1.53, 3.33), "rot": Vector3(0, -90, 0), "flat": false},
	{"tex": "note_10_lift.png", "name": "ЛИФТ РАБОТАЕТ", "pos": Vector3(-21.561, 1.53, 3.33), "rot": Vector3(0, -90, 0), "flat": false},
	{"tex": "note_10_lift.png", "name": "ЛИФТ РАБОТАЕТ", "pos": Vector3(-3.765, 1.53, 3.33), "rot": Vector3(0, -90, 0), "flat": false},
	{"tex": "note_10_lift.png", "name": "ЛИФТ РАБОТАЕТ", "pos": Vector3(14.031, 1.53, 3.33), "rot": Vector3(0, -90, 0), "flat": false},
	{"tex": "note_10_lift.png", "name": "ЛИФТ РАБОТАЕТ", "pos": Vector3(31.827, 1.53, 3.33), "rot": Vector3(0, -90, 0), "flat": false},
]

# --- NPC района: алкаши, бомж и наркоманы в капюшонах (2D-спрайты, E — реплика) ---
# pos = (x, z) в Godot; gy — уровень пола под ногами (асфальт двора -0.425, плита остановки -0.30)
const NPCS := [
	{
		"id": "tolya", "name": "АЛКАШ ТОЛЯ • У ГАРАЖЕЙ", "tex": "npc_tolya.png", "face": "npc_tolya_face.png",
		"pos": Vector2(-34.2, 18.15), "gy": -0.425, "tint": Color(0.70, 0.72, 0.80, 0.96),
		"sway": 0.9, "twitch": 0.15, "phase": 0.3,
		"lines": [
			"Слышь, есть чё?.. Не, серьёзно. Третий день сухой.",
			"Гараж № 10 не открывай. Там не машина. Там... не машина.",
			"Лифт, говоришь, работает? Ха. Я тоже работал. Пока не сломался.",
		],
	},
	{
		"id": "temnyy", "name": "ТЁМНЫЙ • ОТКРЫТЫЙ ГАРАЖ", "tex": "npc_temnyy.png", "face": "npc_temnyy_face.png",
		"pos": Vector2(-24.55, 19.25), "gy": -0.425, "tint": Color(0.62, 0.64, 0.74, 0.95),
		"sway": 0.35, "twitch": 1.0, "phase": 1.7,
		"lines": [
			"Тише. Слышишь? Стены дышат. Особенно на седьмом.",
			"Я видел дверь. В квартире. Прямо за шкафом. Она была... неправильная.",
			"Не смотри на цифры долго. Они начинают смотреть в ответ.",
		],
	},
	{
		"id": "gena", "name": "АЛКАШ ГЕНА • У ЛАРЬКА", "tex": "npc_gena.png", "face": "npc_gena_face.png",
		"pos": Vector2(-19.5, 12.35), "gy": -0.425, "tint": Color(0.68, 0.72, 0.76, 0.96),
		"sway": 1.0, "twitch": 0.1, "phase": 2.6,
		"lines": [
			"Ларёк закрыт. Уже семь лет как закрыт. А пиво всё пахнет.",
			"Ты из семьдесят седьмой? Не видал такую. Там раньше старуха жила... или это не старуха была.",
			"Налей — расскажу, что на шестом этаже. Шучу. Не расскажу. Налей.",
		],
	},
	{
		"id": "kostya", "name": "КОСТЯ • НА ПЛОЩАДКЕ", "tex": "npc_kostya.png", "face": "npc_kostya_face.png",
		"pos": Vector2(12.35, 17.55), "gy": -0.425, "tint": Color(0.66, 0.66, 0.74, 0.95),
		"sway": 0.4, "twitch": 1.0, "phase": 4.1,
		"lines": [
			"Качели скрипят, хотя ветра нет. Значит, кто-то качается.",
			"Хочешь совет? Не ищи выход. Ищи комнату. Выход всегда в комнате.",
			"Мне говорили: на седьмом этаже лифт открывается в другое место. Я проверял. Открывается.",
		],
	},
	{
		"id": "bomzh", "name": "БОМЖ • НА ОСТАНОВКЕ", "tex": "npc_bomzh.png", "face": "npc_bomzh_face.png",
		"pos": Vector2(58.35, 47.35), "gy": -0.30, "tint": Color(0.66, 0.68, 0.76, 0.96),
		"sway": 0.7, "twitch": 0.3, "phase": 5.3,
		"lines": [
			"Автобус номер семь не приходит. Никогда не приходил.",
			"Я тут на всякий случай. Вдруг придёт. Вдруг он тоже хочет домой.",
			"Не садись в последний. Он едет не в депо.",
		],
	},
	{
		"id": "krysa", "name": "КРЫСА • У МАГАЗИНА", "tex": "npc_krysa.png", "face": "npc_krysa_face.png",
		"pos": Vector2(107.3, 23.0), "gy": -0.425, "tint": Color(0.64, 0.68, 0.78, 0.95),
		"sway": 0.45, "twitch": 1.0, "phase": 0.9,
		"lines": [
			"Шестёрочка. Ха. Раньше тут был универсам. А до него — тоже что-то было.",
			"Продукты кончаются, а магазин всё ближе. Странно, да?",
			"У меня карта постоянного покупателя. На ней мой номер. Он всё время меняется.",
		],
	},
	{
		"id": "kolyan", "name": "АЛКАШ КОЛЯН • У БОЧКИ", "tex": "npc_kolyan.png", "face": "npc_kolyan_face.png",
		"pos": Vector2(-22.35, 18.55), "gy": -0.425, "tint": Color(0.74, 0.70, 0.74, 0.96),
		"sway": 0.8, "twitch": 0.1, "phase": 3.4,
		"lines": [
			"Греемся, пока дом не прогрелся. Он вообще не прогревается.",
			"Слышал, на седьмом этаже лифт открывается не туда. Я бы проверил, да боюсь.",
			"Кто последний — тот и вода. Хотя вода давно кончилась.",
		],
	},
	{
		"id": "petrovich", "name": "ПЕТРОВИЧ • У БОЧКИ", "tex": "npc_petrovich.png", "face": "npc_petrovich_face.png",
		"pos": Vector2(-20.05, 18.6), "gy": -0.425, "tint": Color(0.72, 0.70, 0.76, 0.96),
		"sway": 0.7, "twitch": 0.15, "phase": 5.9,
		"lines": [
			"В этом доме семь этажей и семь бед. Мы тут как раз седьмую и греем.",
			"Квартира семьдесят семь? Не слышал такую. И ты не слышал. Понял?",
			"Бочка — она как лифт. Пока горит — все свои.",
		],
	},
]
const NPC_PIXEL := 0.0024

var player: CharacterBody3D
var houses: Node3D
var post_rect: ColorRect
var post_layer: CanvasLayer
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

# --- NPC района (алкаши/наркоманы в капюшонах) ---
var npcs: Array = []

# --- Звук ---
var snd: Dictionary = {}
var amb_in: AudioStreamPlayer
var amb_out: AudioStreamPlayer
var step_player: AudioStreamPlayer
var sfx_player: AudioStreamPlayer
var blip_player: AudioStreamPlayer
var _creak_timer := 9.0

# --- атмосфера квартир / интерактив (грузится из apartment_lights.json) ---
var _hall_lights: Array = []          # OmniLight прихожих/коридорчиков
var _room_lights: Array = []          # OmniLight жилых комнат
var fx_bulbs: Array = []              # плафоны (можно включать/выключать)
var fx_tvs: Array = []                # экраны телевизоров
var fx_radios: Array = []             # шкалы радиоприёмников
var fx_glows: Array = []              # свет из-под двери + мини-подсветка у порога
var _glow_by_apt: Dictionary = {}     # номер квартиры -> glow
var interactives: Array = []          # всё, на что можно нажать E (выключатели, ТВ, радио, ящики)
var _door_sounds: Array = []          # приглушённые звуки за дверями
var toast_label: Label
var _toast_text := ""
var _toast_t := 0.0

# --- пауза / сохранения / настройки / интро ---
var _world_env: Environment
var pause_root: Control
var pause_open := false
var btn_load: Button
var lbl_sens: Label
var lbl_bright: Label
var btn_filter: Button
var intro_label: Label
var _intro_t := 0.0
var _sens := 1.0               # множитель чувствительности мыши (0.3..3.0)
var _bright := 1.0             # множитель яркости (0.6..1.6)

# --- лифты и двери квартир ---
var lifts: Array = []          # [0] восточный (side +1), [1] западный (side -1)
var lift_doorways: Array = []  # 14 проёмов × 2 створки + коллайдер
var lift_targets: Array = []   # {kind, side, floor} для интерактива
var lift_ui: Control
var lift_ui_title: Label
var lift_ui_buttons: Array = []
var lift_ui_side := 1
var lift_ui_floor := 1
var lift_fade: ColorRect
var _lift_traveling := false
var apt_doors: Array = []      # 126 створок входных дверей квартир на петлях


var entry_set
var old_house := "--old-house" in OS.get_cmdline_user_args() or "--baseline" in OS.get_cmdline_user_args()

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	_build_world()
	_build_player()
	_build_notes()
	_build_npcs()
	_build_overlay()
	_build_ui()
	_build_audio()
	_build_fixtures()
	_apply_hd_ui()
	_load_settings()
	if not "--baseline" in args:
		var room := preload("res://scripts/room77.gd").new()
		add_child(room)
		room.build(self)
	if not old_house:
		entry_set = preload("res://scripts/house_finish.gd").new()
		add_child(entry_set)
		entry_set.build(self)
	var district := preload("res://scripts/district.gd").new()
	add_child(district)
	district.build(self)
	if "--core-shots" in args:
		_auto = true
		_core_shots()
	elif "--check-stairs" in args:
		_auto = true
		_check_stairs()
	elif "--check-shafts" in args:
		_auto = true
		_check_shafts()
	elif "--district" in args:
		_auto = true
		_district_views()
	elif "--inspect77" in args:
		_auto = true
		_inspect77()
	elif "--house-walk" in args:
		_auto = true
		_house_walk()
	elif "--house-pictures" in args:
		_auto = true
		_house_pictures()
	elif "--room77-test" in args:
		_auto = true
		_room77_test()
	elif "--screenshot" in args:
		_auto = true
		_run_screenshot_tour()
	elif "--autotest" in args:
		_auto = true
		_run_autotest()
	elif "--bench" in args:
		_auto = true
		_run_bench()
	else:
		_start_intro()


# ============================================================================ HD-ГРАФИКА (как MiSide: чистая картинка 720p)
func _apply_hd_ui() -> void:
	# Рендер 1280×720, MSAA 4x + FXAA; интерфейс (сверстан под 854×480) масштабируем в 1.5 раза.
	# Слой пост-обработки (post_layer) не масштабируем — он читает экран целиком.
	get_viewport().msaa_3d = Viewport.MSAA_2X
	get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA
	for c in get_children():
		if c is CanvasLayer and c != post_layer:
			c.scale = Vector2(1.5, 1.5)


# ============================================================================ МИР
func _build_world() -> void:
	var packed: PackedScene = load(GLB_PATH)
	houses = packed.instantiate()
	add_child(houses)
	# A corrupt bundle crosses ceilings and walls. Omit it before collision baking.
	for cable in houses.find_children("Э7_Кабели_потолок","MeshInstance3D",true,false):
		if cable.mesh.get_aabb().size.y > 3.3:
			cable.free()
	preload("res://scripts/stair_core.gd").prepare(houses)
	_align_room77()
	_tune_materials()
	var n_meshes := 0
	var n_skip := 0
	for node in houses.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi.mesh == null:
			continue
		if not old_house and mi.name in ["Э1_Двери_подъездов","Э1_Филенки_дверей_подъездов"]:
			mi.hide()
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
	_setup_environment()
	_setup_lights()


func _tune_materials() -> void:
	# Возвращаем материалам цветовые множители из Blender (они теряются при экспорте в glTF).
	var seen := {}
	var n_tuned := 0
	var n_norm := 0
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
				# HD: анизотропная фильтрация (чёткие текстуры на стенах/полах под углом) + лёгкая «подсветка» альбедо
				sm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				var tinted := false
				for key in MAT_TINTS.keys():
					if key in nm:
						sm.albedo_color = MAT_TINTS[key]
						n_tuned += 1
						tinted = true
						break
				if "Район_панелька" in nm:
					# дальние панельки: лунная подсветка фасада самой текстурой (иначе чёрный силуэт с окнами-звёздами)
					sm.emission_enabled = true
					sm.emission = Color(0.55, 0.65, 0.95)
					sm.emission_energy_multiplier = 0.16
					sm.emission_texture = sm.albedo_texture
					sm.albedo_color = Color(1.12, 1.12, 1.16)
					n_tuned += 1
				elif "Район_окно_тёплый" in nm:
					sm.emission_energy_multiplier = 1.15
				elif "Район_окно_холодный" in nm:
					sm.emission_energy_multiplier = 1.05
				elif "Магазин_" in nm and sm.emission_enabled:
					# витрина/вывеска «Шестёрочки»: приглушаем эмиссию, чтобы ACES+bloom не выжигали фасад в белое
					sm.emission_energy_multiplier *= 0.42
				elif not tinted:
					# живые, чуть более яркие и насыщенные цвета (стилистика MiSide) — поднимаем альбедо базовых материалов
					var ac := sm.albedo_color
					sm.albedo_color = Color(minf(1.0, ac.r * 1.14 + 0.01), minf(1.0, ac.g * 1.14 + 0.01), minf(1.0, ac.b * 1.14 + 0.01), ac.a)
				if sm.albedo_texture != null and sm.roughness > 0.8:
					sm.roughness = 0.8      # сухие матовые поверхности чуть мягче бликуют
				# 3D-рельеф (normal-map): из имени встроенной текстуры dom_stalinka_tex_xxx.png -> normals/tex_xxx_n.png
				var ntex: Texture2D = null
				if sm.albedo_texture != null:
					var ap: String = sm.albedo_texture.resource_path
					var fname: String = ap.get_file()
					if fname.begins_with("dom_stalinka_"):
						fname = fname.substr(13)
					if fname.ends_with(".png"):
						fname = fname.substr(0, fname.length() - 4)
					var npath := "res://assets/textures/normals/" + fname + "_n.png"
					if ResourceLoader.exists(npath):
						ntex = load(npath)
				elif "краска" in nm:
					var npath2 := "res://assets/textures/normals/noise_plaster_n.png"
					if ResourceLoader.exists(npath2):
						ntex = load(npath2)
				if ntex != null:
					sm.normal_enabled = true
					sm.normal_texture = ntex
					sm.normal_scale = 0.55 if "краска" in nm else 1.0
					n_norm += 1
	print("materials total: ", seen.size(), " tinted: ", n_tuned, " normal-maps: ", n_norm)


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
	for f in 6:
		var y := 3.3*f
		for cx in ENTR_XS:
			_add_ramp(Vector3(cx-1.68,y,-4.3764),Vector3(cx-1.68,y+1.695,-7.15),1.52,.12)
			_add_ramp(Vector3(cx+1.68,y+1.65,-7.4936),Vector3(cx+1.68,y+3.345,-4.72),1.52,.12)


func _setup_environment() -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.022, 0.034, 0.075)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.27, 0.33, 0.52)
	env.ambient_light_energy = 0.41
	# кинематографичный тонемаппинг (ACES) + мягкий bloom + SSAO + лёгкий туман — «сочная» картинка в духе MiSide
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.06
	env.tonemap_white = 6.0
	env.glow_enabled = true
	env.glow_intensity = 0.60
	env.glow_strength = 0.95
	env.glow_bloom = 0.12
	env.glow_hdr_threshold = 1.02
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.ssao_enabled = true
	env.ssao_radius = 1.4
	env.ssao_intensity = 2.6
	env.ssao_power = 1.6
	env.ssao_light_affect = 0.18
	env.fog_enabled = true
	env.fog_light_color = Color(0.06, 0.092, 0.16)
	env.fog_density = 0.008
	env.fog_sky_affect = 0.0
	# объёмный туман: лучи фонарика/фонарей «в воздухе» (эффект кинематографичной ночи)
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = 0.0075
	env.volumetric_fog_albedo = Color(0.78, 0.85, 1.0)
	env.volumetric_fog_emission = Color(0.03, 0.045, 0.08)
	env.volumetric_fog_emission_energy = 0.28
	env.volumetric_fog_length = 56.0
	env.volumetric_fog_detail_spread = 2.0
	env.volumetric_fog_anisotropy = 0.55
	env.volumetric_fog_ambient_inject = 0.25
	env.adjustment_enabled = true
	env.adjustment_brightness = 1.03
	env.adjustment_contrast = 1.10
	env.adjustment_saturation = 1.14
	we.environment = env
	_world_env = env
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
	moon.light_energy = 0.61
	moon.shadow_enabled = true
	moon.directional_shadow_max_distance = 90.0
	moon.light_specular = 0.25
	moon.shadow_blur = 1.6
	moon.light_volumetric_fog_energy = 1.0
	add_child(moon)
	moon.position = Vector3(0.0, 30.0, 0.0)
	moon.look_at(moon.position + Vector3(-0.47, -0.47, -0.67), Vector3.UP)

	# Уличные фонари (Blender: x, y, z=4.88 -> Godot: x, 4.88, -(y-1.23))
	for p in [Vector3(-1.0, 4.88, 14.43), Vector3(26.5, 4.88, 14.43), Vector3(-18.4, 4.88, 14.53), Vector3(45.0, 4.88, 21.23)]:
		var sl := _add_omni(p, Color(0.58, 0.72, 1.0), 9.5, 28.0, true, 1.15)
		sl.light_volumetric_fog_energy = 2.2
	# Фонари вдоль улицы к магазину (Blender x = 76, 98, 120, 142; y = -35.55)
	for rx in [76.0, 98.0, 120.0, 142.0]:
		var rl := _add_omni(Vector3(rx, 4.62, 36.75), Color(0.62, 0.74, 1.0), 9.0, 27.0, false, 1.18)
		rl.light_volumetric_fog_energy = 2.0

	# Лампы над подъездами (5 шт.; мягче, чтобы не засвечивать стену с номером этажа) — тёплые, с лёгким объёмным ореолом
	for x in ENTR_XS:
		var el := _add_omni(Vector3(x, 2.46, 10.32), Color(1.0, 0.58, 0.28), 3.0, 7.6, false, 1.3)
		el.light_volumetric_fog_energy = 1.6

	# Костёр в бочке у гаражей (мигающий тёплый свет; сам огонь — в меше «Район_Бочка_огонь»)
	var fire_l := _add_omni(Vector3(-21.2, 0.62, 18.0), Color(1.0, 0.46, 0.14), 2.9, 8.0, false, 1.45)
	fire_l.set_meta("base_energy", 2.9)
	fire_l.set_meta("phase", 4.2)
	fire_l.light_volumetric_fog_energy = 1.5
	corridor_lights.append(fire_l)

	# Магазин «ШЕСТЁРОЧКА» (сдвинут дальше по улице на +46 м: x≈102..116): тёпло-белый свет у входа и засветка вывески
	_add_omni(Vector3(99.6, 2.15, 15.0), Color(1.0, 0.86, 0.64), 3.6, 17.5, false, 1.25)
	_add_omni(Vector3(101.3, 3.95, 15.0), Color(1.0, 0.82, 0.45), 1.0, 15.5, false, 1.35)
	_add_omni(Vector3(101.2, 2.6, 19.6), Color(0.55, 0.85, 0.60), 0.9, 9.5, false, 1.4)   # отсвет от южной витрины

	# Свет в комнате ГГ на 6-м этаже (+16.5 м; Blender: x, y, z -> Godot: x, z+16.5, -y)
	_add_omni(Vector3(-30.391, 17.65, 8.62), Color(0.35, 0.58, 1.0), 1.95, 7.0, false, 1.45)  # монитор
	_add_omni(Vector3(-29.561, 17.52, 9.08), Color(0.25, 0.85, 0.50), 0.85, 4.6, false, 1.4)  # чат на втором экране
	_add_omni(Vector3(-30.041, 18.30, 9.00), Color(0.30, 0.42, 0.75), 0.55, 5.5, false, 1.3)  # щели в окнах
	_add_omni(Vector3(-28.091, 16.62, 5.15), Color(1.0, 0.55, 0.26), 0.5, 2.8, false, 1.4)    # щель под дверью
	_add_omni(Vector3(-29.841, 18.40, 7.10), Color(0.30, 0.42, 0.70), 0.5, 7.5, false, 1.3)    # отсвет

	# Тусклый красный отсвет кабин лифтов 7-го этажа (точка прибытия) — во всех 5 подъездах
	for wx in LIFT_WALLS:
		_add_omni(Vector3(float(wx), 21.05, LIFT_ZC-.75), Color(1.0, 0.16, 0.10), 1.35, 6.5, false, 1.4)

	# Лампы в коридорах крыльев и лестничных кабинах всех этажей (цвет с примесью греха этажа), с мерцанием
	for f in range(7):
		var ybase := float(f) * 3.3 + 2.74
		var col: Color = Color(1.0, 0.84, 0.68).lerp(SIN_COLORS[f], 0.56)
		for k in range(N_CORES):
			var wx_c: float = (float(WING_X0S[k]) + float(WING_X1S[k])) * 0.5
			var l := _add_omni(Vector3(wx_c, ybase, 0.0), col, 1.18, 9.2, false, 1.45)
			l.set_meta("base_energy", 1.18)
			l.set_meta("phase", float(f) * 1.7 + float(k) * 0.9)
			corridor_lights.append(l)
			var cx_c: float = float(CORE_X0S[k]) + 2.0
			var l2 := _add_omni(Vector3(cx_c, ybase, 0.0), col, 1.02, 7.8, false, 1.55)
			l2.set_meta("base_energy", 1.02)
			l2.set_meta("phase", float(f) * 1.1 + float(k) * 1.3 + 0.5)
			corridor_lights.append(l2)


# ============================================================================ ИГРОК
func _build_player() -> void:
	player = CharacterBody3D.new()
	player.name = "Player"
	player.set_script(load("res://scripts/player.gd"))
	add_child(player)
	player.game = self
	player.stepped.connect(_on_step)
	player.place_eye(START_EYE, START_TARGET)
	player.flashlight.visible = false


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
		if str(nd["tex"]) == "note_10_lift.png":
			mi.position = Vector3(ENTR_XS[i-LIFT_NOTE_BASE]-.245,1.53,LIFT_ZC-.025)
			mi.rotation_degrees = Vector3.ZERO
		else:
			mi.rotation_degrees = nd["rot"]
		add_child(mi)
		notes.append({"node": mi, "name": nd["name"], "pos": mi.position, "read": false})


# ============================================================================ NPC РАЙОНА
func _build_npcs() -> void:
	for i in range(NPCS.size()):
		var nd: Dictionary = NPCS[i]
		var tp: String = NPC_TEX_DIR + str(nd["tex"])
		if not ResourceLoader.exists(tp):
			continue
		var tex: Texture2D = load(tp)
		var sp := Sprite3D.new()
		sp.texture = tex
		sp.pixel_size = NPC_PIXEL
		sp.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		sp.shaded = false
		sp.double_sided = true
		sp.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		var h: float = float(tex.get_height()) * NPC_PIXEL
		var p2: Vector2 = nd["pos"]
		var base := Vector3(p2.x, float(nd["gy"]) + h * 0.5, p2.y)
		sp.position = base
		sp.modulate = nd["tint"]
		add_child(sp)
		var face_path: String = NPC_TEX_DIR + str(nd["face"])
		npcs.append({
			"id": str(nd["id"]), "name": str(nd["name"]), "lines": nd["lines"], "sprite": sp,
			"base": base, "phase": float(nd["phase"]), "sway": float(nd["sway"]), "twitch": float(nd["twitch"]),
			"tint": nd["tint"], "face": face_path, "times": 0,
		})
	print("npcs: ", npcs.size())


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
	post_layer = CanvasLayer.new()
	post_layer.layer = 4
	add_child(post_layer)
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
	sh.set_shader_parameter("res", Vector2(1280.0, 720.0))
	post_rect.material = sh
	post_layer.add_child(post_rect)

	var layer := CanvasLayer.new()
	layer.layer = 5
	add_child(layer)

	var cross := ColorRect.new()
	cross.color = Color(0.95, 0.95, 0.9, 0.5)
	cross.position = Vector2(426.0, 239.0)
	cross.size = Vector2(2.0, 2.0)
	cross.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(cross)

	title_label = _label(layer, "ДОМ 7  •  прототип", Vector2(10, 6), Vector2(300, 16), 11, Color(0.86, 0.82, 0.74, 0.5))
	hint_label = _label(layer, "WASD — идти  •  Shift — бежать  •  F — фонарик  •  E — взаимодействие  •  V — фильтр  •  Esc — пауза",
		Vector2(10, 460), Vector2(834, 16), 11, Color(0.86, 0.84, 0.78, 0.72))
	prompt_label = _label(layer, "", Vector2(127, 430), Vector2(600, 20), 14, Color(1.0, 0.88, 0.60, 0.96), HORIZONTAL_ALIGNMENT_CENTER)
	prompt_label.visible = false
	toast_label = _label(layer, "", Vector2(77, 402), Vector2(700, 20), 13, Color(0.92, 0.86, 0.72, 0.0), HORIZONTAL_ALIGNMENT_CENTER)
	intro_label = _label(layer, "ДЕНЬ 47  •  02:13\nЕЩЁ ОДНА КАТКА — И ВСЁ.", Vector2(77, 344), Vector2(700, 44), 15, Color(0.95, 0.89, 0.77, 1.0), HORIZONTAL_ALIGNMENT_CENTER)
	intro_label.modulate = Color(1.0, 1.0, 1.0, 0.0)
	intro_label.visible = false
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

	# --- диалоговое окно (NPC района) ---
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
	dialog_root.add_child(dialog_portrait)
	dialog_name = _label(dialog_root, "", Vector2(186, 320), Vector2(400, 18), 14, Color(0.96, 0.82, 0.52, 0.96))
	dialog_text = _label(dialog_root, "", Vector2(186, 346), Vector2(646, 92), 16, Color(0.94, 0.93, 0.88, 0.98))
	dialog_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_label(dialog_root, "E / Пробел — далее", Vector2(650, 452), Vector2(190, 16), 11, Color(0.82, 0.78, 0.70, 0.75), HORIZONTAL_ALIGNMENT_RIGHT)
	_build_pause_ui()
	_build_lift_ui()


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
			"bang_1", "bang_2", "glitch", "blip", "hum_loop", "amb_interior_loop", "amb_exterior_loop",
			"tv_loop", "door_tv", "radio_loop", "door_radio", "door_steps", "door_cry", "click", "mail_clank",
			"lift_ding", "lift_doors", "lift_move"]:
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
	return abs(gp.x) < 44.7 and abs(gp.z) < 9.8 and gp.y > -0.5 and gp.y < 23.1


# ============================================================================ ВЗАИМОДЕЙСТВИЕ / UI-ЛОГИКА
func _open_paper(tex_file: String, _title: String) -> void:
	# показать лист бумаги (записку, письмо из ящика): текстура из assets/textures/notes/
	ui_open = true
	_ui_mode = "note"
	_cur_note_idx = -1
	var tp: String = NOTE_TEX_DIR + tex_file
	if ResourceLoader.exists(tp):
		note_rect.texture = load(tp)
	note_root.visible = true
	prompt_label.visible = false
	_set_hud_visible(false)
	_play_sfx("paper", -6.0, randf_range(0.92, 1.08))


func _open_note(idx: int) -> void:
	if idx < 0 or idx >= notes.size():
		return
	notes[idx]["read"] = true
	_open_paper(str(NOTES_DATA[idx]["tex"]), str(notes[idx]["name"]))


func _show_toast(txt: String) -> void:
	_toast_text = txt
	_toast_t = 2.8


func _open_mailbox(mb: Dictionary) -> void:
	_play_sfx("mail_clank", -7.0, randf_range(0.94, 1.06))
	if str(mb["tex"]) == "":
		_show_toast("Ящик № %d пуст. Только пыль и старые квитанции." % int(mb["num"]))
		return
	_open_paper(str(mb["tex"]), str(mb["title"]))


func _close_note() -> void:
	note_root.visible = false
	_cur_note_idx = -1
	ui_open = false
	_ui_mode = ""
	_set_hud_visible(true)
	_play_sfx("paper", -15.0, 1.05)


func _start_dialogue(lines: Array, dname := "", dface := "") -> void:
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
	if dialog_name != null:
		dialog_name.text = dname
	if dialog_portrait != null:
		var fp := dface
		if fp != "" and ResourceLoader.exists(fp):
			dialog_portrait.texture = load(fp)
		else:
			dialog_portrait.texture = null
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
		if not notes[i]["node"].visible:
			continue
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
	# NPC района (алкаши/наркоманы в капюшонах)
	for ni in range(npcs.size()):
		var ns: Sprite3D = npcs[ni]["sprite"]
		var np_: Vector3 = ns.global_position
		var ndv: Vector3 = np_ - eye
		var ndist: float = ndv.length()
		if ndist > 0.2 and ndist <= 3.8 and fwd.dot(ndv / ndist) >= 0.88 and _los_clear(eye, np_, ndist):
			if ndist < best_d:
				best_d = ndist
				best = {"kind": "npc", "idx": ni}
	# выключатели, телевизоры, радио, почтовые ящики
	for ii in range(interactives.size()):
		var it: Dictionary = interactives[ii]
		var ip: Vector3 = it["pos"]
		var idv: Vector3 = ip - eye
		var along: float = idv.dot(fwd)
		if along < 0.12 or along > float(it["maxd"]):
			continue
		var perp: float = (idv - fwd * along).length()
		if perp > float(it["r"]) + along * 0.07:
			continue
		if not _los_clear(eye, ip, idv.length()):
			continue
		var score: float = along + perp * 2.5
		if score < best_d:
			best_d = score
			best = {"kind": str(it["kind"]), "idx": ii}
	return best


func _prompt_for(t: Dictionary) -> String:
	var kind := str(t["kind"])
	if kind == "note":
		return "[ E ]   Прочитать: " + str(notes[int(t["idx"])]["name"])
	if kind == "npc":
		return "[ E ]   Заговорить: " + str(npcs[int(t["idx"])]["name"]).split(" • ")[0]
	var it: Dictionary = interactives[int(t["idx"])]
	var sub: int = int(it.get("idx", -1))
	match kind:
		"switch":
			var lb: Dictionary = fx_bulbs[sub]
			return "[ E ]   Выключатель: " + ("выключить свет" if lb["on"] else "включить свет")
		"tv":
			return "[ E ]   Телевизор: " + ("выключить" if fx_tvs[sub]["on"] else "включить")
		"radio":
			return "[ E ]   Радио: " + ("выключить" if fx_radios[sub]["on"] else "включить")
		"mailbox":
			if str(it["tex"]) != "":
				return "[ E ]   Открыть: Почтовый ящик № %d" % int(it["num"])
			return "[ E ]   Проверить: Почтовый ящик № %d" % int(it["num"])
		"entry":
			return "[ E ]   " + ("Закрыть дверь подъезда" if entry_set.doors[sub].open else "Открыть дверь подъезда")
		"door":
			return "[ E ]   " + ("Закрыть дверь" if bool(apt_doors[sub]["open"]) else "Открыть дверь")
		"lift_call":
			var lt: Dictionary = lift_targets[sub]
			var lL: Dictionary = lifts[int(lt["idx"])]
			if int(lL["floor"]) == int(lt["floor"]):
				return "[ E ]   Лифт: " + ("закрыть двери" if float(lL["door_target"]) > 0.5 else "открыть двери")
			return "[ E ]   Вызвать лифт"
		"lift_panel":
			return "[ E ]   Кнопки лифта: выбрать этаж"
	return ""


func _update_prompt() -> void:
	if ui_open:
		prompt_label.visible = false
		_prompt_target = {}
		return
	_prompt_target = _find_target()
	if _prompt_target.is_empty():
		prompt_label.visible = false
	else:
		prompt_label.text = _prompt_for(_prompt_target)
		prompt_label.visible = true


func _try_interact() -> void:
	if _prompt_target.is_empty():
		return
	var kind := str(_prompt_target["kind"])
	var idx := int(_prompt_target["idx"])
	if kind == "note":
		_open_note(idx)
		return
	if kind == "npc":
		_talk_to_npc(idx)
		return
	var it: Dictionary = interactives[idx]
	var sub: int = int(it.get("idx", -1))
	if kind == "switch":
		_toggle_lamp(sub)
	elif kind == "tv":
		_toggle_tv(sub)
	elif kind == "radio":
		_toggle_radio(sub)
	elif kind == "mailbox":
		_open_mailbox(it)
	elif kind == "entry":
		entry_set.toggle(sub)
	elif kind == "door":
		_toggle_door(sub)
	elif kind == "lift_call":
		var lc: Dictionary = lift_targets[sub]
		_on_lift_call(int(lc["idx"]), int(lc["floor"]))
	elif kind == "lift_panel":
		var lpz: Dictionary = lift_targets[sub]
		_on_lift_panel(int(lpz["idx"]), int(lpz["floor"]))


func _talk_to_npc(idx: int) -> void:
	if idx < 0 or idx >= npcs.size():
		return
	var n: Dictionary = npcs[idx]
	var lines: Array = n["lines"]
	if lines.is_empty():
		return
	var k := int(n["times"]) % lines.size()
	n["times"] = int(n["times"]) + 1
	_start_dialogue([str(lines[k])], str(n["name"]), str(n["face"]))


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		var key := (event as InputEventKey).keycode
		if key == KEY_ESCAPE:
			if _ui_mode == "note":
				_close_note()
			elif _ui_mode == "dialog":
				_close_dialogue()
			elif _ui_mode == "pause":
				_close_pause()
			elif _ui_mode == "lift_ui":
				_close_lift_ui()
			elif not _auto:
				_open_pause()
			get_viewport().set_input_as_handled()
			return
		if _ui_mode == "note":
			if key == KEY_E or key == KEY_SPACE:
				_close_note()
			get_viewport().set_input_as_handled()
		elif _ui_mode == "dialog":
			if key == KEY_E or key == KEY_SPACE or key == KEY_ENTER:
				_dialog_advance()
			get_viewport().set_input_as_handled()
		elif _ui_mode == "lift_ui":
			var fk := -1
			if key >= KEY_1 and key <= KEY_7:
				fk = key - KEY_1 + 1
			elif key >= KEY_KP_1 and key <= KEY_KP_7:
				fk = key - KEY_KP_1 + 1
			if fk > 0:
				_on_lift_floor_chosen(fk)
			get_viewport().set_input_as_handled()
		elif _ui_mode == "pause":
			pass
		else:
			if key == KEY_F3 and not ui_open:
				player.toggle_flight()
			elif key == KEY_V:
				post_rect.visible = not post_rect.visible
				_save_settings()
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
	# --- атмосфера квартир ---
	# телевизоры: лёгкое мерцание экрана
	for tv in fx_tvs:
		if tv["on"]:
			var tph: float = tv["phase"]
			var tf := 0.88 + 0.08 * sin(_t * 9.0 + tph) + 0.04 * sin(_t * 23.0 + tph * 2.1)
			if sin(_t * 1.3 + tph) > 0.985:
				tf *= 0.55
			tv["mat"].emission_energy_multiplier = float(tv["base"]) * tf
	# свет из-под дверей: иногда гаснет, когда проходишь мимо
	if not fx_glows.is_empty():
		var gp0: Vector3 = player.global_position
		for g in fx_glows:
			if not g["flick"] or not g["on"]:
				continue
			if absf(gp0.y - float(g["y0"])) > 2.6:
				if g["dark"]:
					g["dark"] = false
					_apply_glow(g)
				continue
			var gd: float = Vector2(gp0.x - float(g["x"]), gp0.z - float(g["z"])).length()
			if gd < 3.4:
				g["timer"] = float(g["timer"]) - delta
				if float(g["timer"]) <= 0.0:
					if g["dark"]:
						g["dark"] = false
						g["timer"] = randf_range(1.8, 4.8)
					else:
						g["dark"] = true
						g["timer"] = randf_range(0.7, 2.3)
					_apply_glow(g)
			elif g["dark"]:
				g["dark"] = false
				g["timer"] = randf_range(0.4, 1.4)
				_apply_glow(g)
	# звуки за дверями: затихают, когда подходишь вплотную
	if not _door_sounds.is_empty():
		var pp: Vector3 = player.global_position
		for ds in _door_sounds:
			var sp: Vector3 = ds["pos"]
			var dd: float = Vector3(pp.x - sp.x, 0.0, pp.z - sp.z).length()
			if absf(pp.y - (sp.y - 1.05)) > 2.6:
				dd = 99.0
			var fade: float = clampf((dd - 1.05) / 1.75, 0.0, 1.0)
			fade = fade * fade * (3.0 - 2.0 * fade)
			var wob: float = 1.0 + 0.10 * sin(_t * 0.7 + float(ds["phase"]))
			ds["p"].volume_db = linear_to_db(maxf(float(ds["base_lin"]) * fade * wob, 0.0004))
	# тост-сообщение (пустой ящик и т.п.)
	if _toast_t > -0.1:
		_toast_t -= delta
		if toast_label != null:
			toast_label.text = _toast_text if _toast_t > 0.0 else ""
			toast_label.add_theme_color_override("font_color", Color(0.92, 0.86, 0.72, clampf(_toast_t, 0.0, 1.0)))
	# вступительный текст (День 47…)
	if _intro_t > 0.0 and intro_label != null:
		_intro_t = maxf(0.0, _intro_t - delta)
		var ia: float = clampf((INTRO_TIME - _intro_t) / 1.0, 0.0, 1.0) * clampf(_intro_t / 1.6, 0.0, 1.0)
		intro_label.modulate = Color(1.0, 1.0, 1.0, ia)
		intro_label.visible = _intro_t > 0.0
	# двери квартир: плавное открытие/закрытие створок на петлях
	for dr in apt_doors:
		if absf(float(dr["cur"]) - float(dr["t"])) > 0.001:
			dr["cur"] = move_toward(float(dr["cur"]), float(dr["t"]), delta * 2.7)
			var dce: float = float(dr["cur"])
			var dcs := dce * dce * (3.0 - 2.0 * dce)
			dr["pivot"].rotation.y = float(dr["open_ang"]) * dcs
	# лифты: створки, прибытие кабины
	if not lift_doorways.is_empty():
		var lchanged := false
		for dw in lift_doorways:
			var ll2: Dictionary = lifts[int(dw["idx"])]
			var ltgt: float = 1.0 if (int(ll2["floor"]) == int(dw["floor"]) and float(ll2["door_target"]) > 0.5) else 0.0
			if absf(float(dw["cur"]) - ltgt) > 0.001:
				dw["cur"] = move_toward(float(dw["cur"]), ltgt, delta * 2.4)
				lchanged = true
		for ll3 in lifts:
			if float(ll3["timer"]) > 0.0:
				ll3["timer"] = float(ll3["timer"]) - delta
				if float(ll3["timer"]) <= 0.0:
					if str(ll3["event"]) == "arrive":
						ll3["door_target"] = 1.0
						_play_sfx("lift_ding", -7.0, 1.0)
						_play_sfx("lift_doors", -10.0, 1.0)
					ll3["event"] = ""
					lchanged = true
		if lchanged:
			_apply_lift_doors(false)
	# NPC района: покачивание (пьяные/обдолбанные), редкие «глитчи»-пропадания
	for n in npcs:
		var ns: Sprite3D = n["sprite"]
		var nph: float = n["phase"]
		var nsw: float = n["sway"]
		var ntw: float = n["twitch"]
		var nb: Vector3 = n["base"]
		var kx := sin(_t * 0.95 + nph)
		var ky := absf(sin(_t * 0.72 + nph * 1.3))
		ns.position = Vector3(nb.x + kx * 0.045 * nsw, nb.y + ky * 0.018 * maxf(nsw, 0.5), nb.z + cos(_t * 0.61 + nph) * 0.02 * nsw)
		var ncol: Color = n["tint"]
		var na: float = ncol.a
		if ntw > 0.5:
			var g := fmod(_t + nph * 0.37, 2.9)
			if g > 2.78:
				na *= 0.5
			elif g > 2.70:
				ns.position.x += sin(_t * 90.0 + nph) * 0.03 * ntw
		ns.modulate = Color(ncol.r, ncol.g, ncol.b, na)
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


# ============================================================================ АТМОСФЕРА КВАРТИР / ИНТЕРАКТИВ
func _make_loop_player(nm: String, pos: Vector3, vol_db: float, maxd: float) -> AudioStreamPlayer3D:
	if not snd.has(nm):
		return null
	var p := AudioStreamPlayer3D.new()
	p.stream = snd[nm]
	p.position = pos
	p.volume_db = vol_db
	p.max_distance = maxd
	p.unit_size = 1.4
	p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	add_child(p)
	p.set_meta("want", false)
	p.finished.connect(func() -> void:
		if bool(p.get_meta("want", false)):
			p.play())
	return p


func _apply_glow(g: Dictionary) -> void:
	var vis: bool = bool(g["on"]) and not bool(g["dark"])
	g["strip"].visible = vis
	g["spill"].visible = vis
	g["light"].visible = vis


func _build_fixtures() -> void:
	var path := "res://scripts/apartment_lights.json"
	if not FileAccess.file_exists(path):
		return
	var fj := FileAccess.open(path, FileAccess.READ)
	if fj == null:
		return
	var jd = JSON.parse_string(fj.get_as_text())
	if typeof(jd) != TYPE_DICTIONARY:
		return
	# --- свет прихожих/коридорчиков и жилых комнат ---
	for lp in jd.get("lights", []):
		var lon: bool = int(lp[3]) == 1
		var l := _add_omni(Vector3(float(lp[0]), float(lp[1]), float(lp[2])), Color(1.0, 0.84, 0.66), 1.55 if lon else 0.0, 10.0, false, 1.15)
		_hall_lights.append(l)
	for rl in jd.get("room_lights", []):
		var cold: bool = int(rl[3]) == 1
		var ron: bool = int(rl[4]) == 1
		var rc := Color(0.76, 0.86, 1.0) if cold else Color(1.0, 0.84, 0.64)
		var re: float = (1.30 if cold else 1.45) if ron else 0.0
		_room_lights.append(_add_omni(Vector3(float(rl[0]), float(rl[1]), float(rl[2])), rc, re, 7.6, false, 1.45))
	# --- плафоны жилых комнат и прихожих + настенные выключатели ---
	var bulb_mesh := SphereMesh.new()
	bulb_mesh.radius = 0.5
	bulb_mesh.height = 1.0
	bulb_mesh.radial_segments = 16
	bulb_mesh.rings = 8
	var sw_mesh := BoxMesh.new()
	sw_mesh.size = Vector3(0.086, 0.12, 0.026)
	var sw_mat := StandardMaterial3D.new()
	sw_mat.albedo_color = Color(0.74, 0.68, 0.50)
	sw_mat.roughness = 0.55
	for lf in jd.get("lamps", []):
		var lcold: bool = int(lf[3]) == 1
		var lon2: bool = int(lf[4]) == 1
		var grp: int = int(lf[5])
		var lidx: int = int(lf[6])
		var apt: int = int(lf[11])
		var bmat := StandardMaterial3D.new()
		bmat.roughness = 0.5
		bmat.emission_enabled = true
		bmat.emission = Color(0.76, 0.86, 1.0) if lcold else Color(1.0, 0.84, 0.60)
		var e_on: float = 1.8 if lcold else 2.1
		bmat.emission_energy_multiplier = e_on if lon2 else 0.0
		bmat.albedo_color = (Color(0.35, 0.38, 0.45) if lcold else Color(0.42, 0.36, 0.25)) if lon2 else Color(0.14, 0.13, 0.12)
		var bm := MeshInstance3D.new()
		bm.mesh = bulb_mesh
		bm.material_override = bmat
		bm.position = Vector3(float(lf[0]), float(lf[1]), float(lf[2]))
		bm.scale = Vector3(0.44, 0.15, 0.44)
		bm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(bm)
		var lnode: OmniLight3D = null
		if grp == 0:
			if lidx >= 0 and lidx < _hall_lights.size():
				lnode = _hall_lights[lidx]
		else:
			if lidx >= 0 and lidx < _room_lights.size():
				lnode = _room_lights[lidx]
		var e_light: float = 1.55 if grp == 0 else (1.30 if lcold else 1.45)
		var bi := fx_bulbs.size()
		fx_bulbs.append({"mat": bmat, "on": lon2, "init": lon2, "cold": lcold, "e_on": e_on, "e_light": e_light,
			"light": lnode, "grp": grp, "apt": apt})
		var sw := MeshInstance3D.new()
		sw.mesh = sw_mesh
		sw.material_override = sw_mat
		sw.position = Vector3(float(lf[7]), float(lf[8]), float(lf[9]))
		sw.rotation.y = float(lf[10])
		add_child(sw)
		interactives.append({"kind": "switch", "pos": sw.position, "r": 0.13, "maxd": 2.3, "idx": bi, "name": "Выключатель"})
	# --- телевизоры (экран + звук) ---
	var tv_mesh := BoxMesh.new()
	tv_mesh.size = Vector3(0.56, 0.30, 0.014)
	for tf in jd.get("tvs", []):
		var ton: bool = int(tf[3]) == 1
		var tpos := Vector3(float(tf[0]), float(tf[1]), float(tf[2]))
		var tmat := StandardMaterial3D.new()
		tmat.roughness = 0.18
		tmat.emission_enabled = true
		tmat.emission = Color(0.48, 0.60, 0.92)
		tmat.albedo_color = Color(0.10, 0.12, 0.16) if ton else Color(0.028, 0.03, 0.034)
		var tmat_base := 1.5
		tmat.emission_energy_multiplier = tmat_base if ton else 0.0
		var tvm := MeshInstance3D.new()
		tvm.mesh = tv_mesh
		tvm.material_override = tmat
		tvm.position = tpos
		tvm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(tvm)
		var ti := fx_tvs.size()
		var taud := _make_loop_player("tv_loop", tpos, -12.0, 8.0)
		if taud != null:
			taud.unit_size = 1.1
			if ton:
				taud.set_meta("want", true)
				taud.play()
		fx_tvs.append({"mat": tmat, "on": ton, "init": ton, "base": tmat_base, "phase": float(ti) * 1.7, "player": taud, "pos": tpos})
		interactives.append({"kind": "tv", "pos": tpos, "r": 0.34, "maxd": 2.6, "idx": ti, "name": "Телевизор"})
	# --- радиоприёмники ---
	for rf in jd.get("radios", []):
		var raxis: int = int(rf[3])
		var rw: float = float(rf[4])
		var rht: float = float(rf[5])
		var rpos := Vector3(float(rf[0]), float(rf[1]), float(rf[2]))
		var rmesh := BoxMesh.new()
		rmesh.size = Vector3(0.018, rht, rw) if raxis == 0 else Vector3(rw, rht, 0.018)
		var rmat := StandardMaterial3D.new()
		rmat.emission_enabled = true
		rmat.emission = Color(1.0, 0.60, 0.22)
		var ri := fx_radios.size()
		var ron2: bool = ((int(rf[6]) * 13 + ri) % 10) < 4
		rmat.emission_energy_multiplier = 1.7 if ron2 else 0.0
		rmat.albedo_color = Color(0.30, 0.24, 0.15) if ron2 else Color(0.05, 0.048, 0.04)
		var rmi := MeshInstance3D.new()
		rmi.mesh = rmesh
		rmi.material_override = rmat
		rmi.position = rpos
		add_child(rmi)
		var raud := _make_loop_player("radio_loop", rpos, -9.0, 9.0)
		if raud != null and ron2:
			raud.set_meta("want", true)
			raud.play()
		fx_radios.append({"mat": rmat, "on": ron2, "init": ron2, "player": raud, "pos": rpos})
		interactives.append({"kind": "radio", "pos": rpos, "r": 0.20, "maxd": 2.4, "idx": ri, "name": "Радио"})
	# --- свет из щелей под дверями, мини-подсветка у порога, звуки за дверями ---
	_build_door_atmo(jd)
	# --- почтовые ящики ---
	_build_mailboxes(jd)
	# --- лифты (динамические створки, кнопки вызова, пульт в кабине) и двери квартир ---
	_build_lifts()
	_build_apt_doors(jd)
	print("fixtures: hall_lights=", _hall_lights.size(), " room_lights=", _room_lights.size(),
		" lamps=", fx_bulbs.size(), " tvs=", fx_tvs.size(), " radios=", fx_radios.size(),
		" glows=", fx_glows.size(), " door_sounds=", _door_sounds.size(), " interactives=", interactives.size(),
		" apt_doors=", apt_doors.size(), " lift_doorways=", lift_doorways.size())


func _build_door_atmo(jd: Dictionary) -> void:
	var spill_mat := StandardMaterial3D.new()
	spill_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	spill_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	spill_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	spill_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	if ResourceLoader.exists(SPILL_TEX):
		spill_mat.albedo_texture = load(SPILL_TEX)
	spill_mat.albedo_color = Color(1.0, 0.80, 0.55, 1.0)
	var strip_mat := StandardMaterial3D.new()
	strip_mat.albedo_color = Color(0.22, 0.15, 0.08)
	strip_mat.roughness = 0.6
	strip_mat.emission_enabled = true
	strip_mat.emission = Color(1.0, 0.74, 0.44)
	strip_mat.emission_energy_multiplier = 3.1
	var sound_kinds := ["door_tv", "door_radio", "door_steps", "door_cry"]
	for dd in jd.get("doors", []):
		var x0: float = float(dd[0])
		var x1: float = float(dd[1])
		var zw: float = float(dd[2])          # -1.0 (север) или +1.0 (юг)
		var fl: int = int(dd[3])
		var num: int = int(dd[4])
		var hall_on: bool = int(dd[5]) == 1
		var seed_v: int = int(dd[7])
		var y0: float = float(fl - 1) * 3.3
		var cx: float = (x0 + x1) * 0.5
		var w: float = x1 - x0
		var sgn: float = signf(zw)            # +1 юг, -1 север
		var root := Node3D.new()
		root.position = Vector3(cx, y0, 0.0)
		add_child(root)
		# светящаяся полоска у порога
		var strip_mesh := BoxMesh.new()
		strip_mesh.size = Vector3(w - 0.10, 0.014, 0.035)
		var strip := MeshInstance3D.new()
		strip.mesh = strip_mesh
		strip.material_override = strip_mat
		strip.position = Vector3(0.0, 0.012, zw - sgn * 0.05)
		strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(strip)
		# тёплое пятно на полу коридора
		var quad := QuadMesh.new()
		quad.size = Vector2(w + 0.26, 0.62)
		var spill := MeshInstance3D.new()
		spill.mesh = quad
		spill.material_override = spill_mat
		spill.position = Vector3(0.0, 0.014, zw - sgn * 0.31)
		spill.rotation_degrees = Vector3(-90.0, 0.0, 0.0 if sgn < 0.0 else 180.0)
		spill.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(spill)
		# мини-подсветка у порога
		var l := OmniLight3D.new()
		l.position = Vector3(cx, y0 + 0.45, zw - sgn * 0.28)
		l.light_color = Color(1.0, 0.70, 0.42)
		l.light_energy = 0.80
		l.omni_range = 3.3
		l.omni_attenuation = 1.7
		l.shadow_enabled = false
		add_child(l)
		var g := {"apt": num, "x": cx, "z": zw - sgn * 0.3, "y0": y0, "strip": strip, "spill": spill, "light": l,
			"on": hall_on, "dark": false, "flick": hall_on and ((seed_v % 100) < 26),
			"timer": 0.4 + float(seed_v % 37) * 0.1}
		_apply_glow(g)
		fx_glows.append(g)
		_glow_by_apt[num] = g
		# приглушённые звуки за дверью: тип и громкость детерминированно от номера квартиры и этажа
		var rng := RandomNumberGenerator.new()
		rng.seed = 1000 + num
		if fl >= 2 and rng.randf() < 0.46:
			var roll := rng.randf()
			var kname := "door_steps"
			if roll < 0.30:
				kname = "door_tv"
			elif roll < 0.48:
				kname = "door_radio"
			elif roll < 0.70:
				kname = "door_cry"
			if snd.has(kname):
				var p := AudioStreamPlayer3D.new()
				p.stream = snd[kname]
				p.position = Vector3(cx, y0 + 1.05, zw - sgn * 0.35)
				p.unit_size = 0.9
				p.max_distance = 6.5
				p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
				p.pitch_scale = rng.randf_range(0.92, 1.08)
				p.set_meta("want", true)
				add_child(p)
				p.finished.connect(func() -> void:
					if bool(p.get_meta("want", false)):
						p.play())
				p.play()
				var fnorm: float = clampf(float(fl - 1) / 6.0, 0.0, 1.0)
				var base_db: float = lerpf(-28.0, -13.0, fnorm) + rng.randf_range(-2.0, 2.0)
				_door_sounds.append({"p": p, "base_lin": db_to_linear(base_db), "pos": p.position,
					"phase": rng.randf() * 6.28})


func _build_mailboxes(jd: Dictionary) -> void:
	var mnames := [
		["mail_01.png", "КВИТАНЦИЯ ЖКХ"],
		["mail_02.png", "ИЗВЕЩЕНИЕ"],
		["mail_03.png", "РЕКЛАМА «ШЕСТЁРОЧКИ»"],
		["mail_04.png", "ПИСЬМО ОТ СОСЕДА"],
		["mail_05.png", "ЗАПИСКА СОСЕДЕЙ"],
		["mail_06.png", "ПАМЯТКА ЖИЛЬЦАМ"],
	]
	for mb in jd.get("mailboxes", []):
		var pos := Vector3(float(mb[0]), float(mb[1]), float(mb[2]))
		var num: int = int(mb[3])
		var rng := RandomNumberGenerator.new()
		rng.seed = 4242 + num * 17
		var content := -1
		if num == 7:
			content = 3
		elif num == 14:
			content = 1
		elif num == 23:
			content = 2
		elif num == 31:
			content = 4
		elif num == 38:
			content = 5
		elif rng.randf() < 0.30:
			var rr := rng.randf()
			content = 0 if rr < 0.42 else (2 if rr < 0.72 else (1 if rr < 0.84 else (5 if rr < 0.94 else 4)))
		interactives.append({"kind": "mailbox", "pos": pos, "r": 0.105, "maxd": 2.2, "num": num,
			"tex": (mnames[content][0] if content >= 0 else ""),
			"title": (mnames[content][1] if content >= 0 else "Пусто")})


func _toggle_lamp(idx: int) -> void:
	_set_lamp(idx, not bool(fx_bulbs[idx]["on"]), true)


func _set_lamp(idx: int, on: bool, sfx: bool) -> void:
	var lb: Dictionary = fx_bulbs[idx]
	lb["on"] = on
	var m: StandardMaterial3D = lb["mat"]
	m.emission_energy_multiplier = float(lb["e_on"]) if on else 0.0
	if on:
		m.albedo_color = Color(0.35, 0.38, 0.45) if lb["cold"] else Color(0.42, 0.36, 0.25)
	else:
		m.albedo_color = Color(0.14, 0.13, 0.12)
	var lnode: OmniLight3D = lb["light"]
	if lnode != null:
		lnode.light_energy = float(lb["e_light"]) if on else 0.0
	if int(lb["grp"]) == 0:
		var g = _glow_by_apt.get(int(lb["apt"]))
		if g != null:
			g["on"] = on
			if not on:
				g["dark"] = false
			_apply_glow(g)
	if sfx:
		_play_sfx("click", -6.0, randf_range(0.92, 1.08))


func _toggle_tv(idx: int) -> void:
	_set_tv(idx, not bool(fx_tvs[idx]["on"]), true)


func _set_tv(idx: int, on: bool, sfx: bool) -> void:
	var tv: Dictionary = fx_tvs[idx]
	tv["on"] = on
	var m: StandardMaterial3D = tv["mat"]
	if on:
		m.emission_energy_multiplier = float(tv["base"])
		m.albedo_color = Color(0.10, 0.12, 0.16)
		if tv["player"] != null:
			tv["player"].set_meta("want", true)
			tv["player"].play()
	else:
		m.emission_energy_multiplier = 0.0
		m.albedo_color = Color(0.028, 0.03, 0.034)
		if tv["player"] != null:
			tv["player"].set_meta("want", false)
			tv["player"].stop()
	if sfx:
		_play_sfx("click", -6.0, randf_range(0.90, 1.05))


func _toggle_radio(idx: int) -> void:
	_set_radio(idx, not bool(fx_radios[idx]["on"]), true)


func _set_radio(idx: int, on: bool, sfx: bool) -> void:
	var rd: Dictionary = fx_radios[idx]
	rd["on"] = on
	var m: StandardMaterial3D = rd["mat"]
	if on:
		m.emission_energy_multiplier = 1.7
		m.albedo_color = Color(0.30, 0.24, 0.15)
		if rd["player"] != null:
			rd["player"].set_meta("want", true)
			rd["player"].play()
	else:
		m.emission_energy_multiplier = 0.0
		m.albedo_color = Color(0.05, 0.048, 0.04)
		if rd["player"] != null:
			rd["player"].set_meta("want", false)
			rd["player"].stop()
	if sfx:
		_play_sfx("click", -6.0, randf_range(0.88, 1.02))


# ============================================================================ ПАУЗА / СОХРАНЕНИЯ / НАСТРОЙКИ
func _mk_sb(bg: Color, border: Color, pad_x: float = 10.0, pad_y: float = 5.0) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(1)
	sb.content_margin_left = pad_x
	sb.content_margin_right = pad_x
	sb.content_margin_top = pad_y
	sb.content_margin_bottom = pad_y
	return sb


func _menu_button(text: String, cb: Callable, w: float = 260.0) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(w, 28)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 13)
	b.add_theme_color_override("font_color", Color(0.90, 0.86, 0.74))
	b.add_theme_color_override("font_hover_color", Color(1.0, 0.90, 0.62))
	b.add_theme_color_override("font_pressed_color", Color(1.0, 0.95, 0.75))
	b.add_theme_color_override("font_disabled_color", Color(0.40, 0.38, 0.34))
	b.add_theme_stylebox_override("normal", _mk_sb(Color(0.050, 0.055, 0.072, 0.94), Color(0.42, 0.36, 0.22, 0.9)))
	b.add_theme_stylebox_override("hover", _mk_sb(Color(0.12, 0.105, 0.08, 0.98), Color(0.95, 0.76, 0.38, 1.0)))
	b.add_theme_stylebox_override("pressed", _mk_sb(Color(0.20, 0.16, 0.08, 1.0), Color(1.0, 0.86, 0.5, 1.0)))
	b.add_theme_stylebox_override("disabled", _mk_sb(Color(0.032, 0.034, 0.042, 0.9), Color(0.16, 0.15, 0.13, 0.9)))
	b.pressed.connect(cb)
	return b


func _build_pause_ui() -> void:
	var pl := CanvasLayer.new()
	pl.layer = 15
	add_child(pl)
	pause_root = Control.new()
	pause_root.anchor_right = 1.0
	pause_root.anchor_bottom = 1.0
	pause_root.mouse_filter = Control.MOUSE_FILTER_STOP
	pause_root.visible = false
	pl.add_child(pause_root)
	var dim := ColorRect.new()
	dim.anchor_right = 1.0
	dim.anchor_bottom = 1.0
	dim.color = Color(0.012, 0.014, 0.024, 0.86)
	pause_root.add_child(dim)
	_label(pause_root, "ДОМ 7", Vector2(0, 38), Vector2(854, 40), 30, Color(0.95, 0.84, 0.58, 0.98), HORIZONTAL_ALIGNMENT_CENTER)
	_label(pause_root, "П А У З А", Vector2(0, 84), Vector2(854, 18), 12, Color(0.70, 0.66, 0.56, 0.85), HORIZONTAL_ALIGNMENT_CENTER)
	var vb := VBoxContainer.new()
	vb.position = Vector2(297, 118)
	vb.size = Vector2(260, 320)
	vb.add_theme_constant_override("separation", 6)
	pause_root.add_child(vb)
	vb.add_child(_menu_button("Продолжить", _on_resume_pressed))
	vb.add_child(_menu_button("Сохранить игру", _on_save_pressed))
	btn_load = _menu_button("Загрузить игру", _on_load_pressed)
	vb.add_child(btn_load)
	vb.add_child(_menu_button("Новая игра", _on_newgame_pressed))
	vb.add_child(_menu_button("Выход из игры", _on_quit_pressed))
	var sp := ColorRect.new()
	sp.color = Color(0.42, 0.36, 0.22, 0.5)
	sp.custom_minimum_size = Vector2(260, 1)
	vb.add_child(sp)
	var hdr := _label(vb, "НАСТРОЙКИ", Vector2(0, 0), Vector2(260, 16), 11, Color(0.72, 0.66, 0.52, 0.9), HORIZONTAL_ALIGNMENT_CENTER)
	hdr.custom_minimum_size = Vector2(260, 16)
	# чувствительность мыши
	var row1 := HBoxContainer.new()
	row1.add_theme_constant_override("separation", 6)
	vb.add_child(row1)
	var l1 := _label(row1, "Мышь", Vector2(0, 0), Vector2(100, 26), 13, Color(0.86, 0.82, 0.72, 0.95))
	l1.custom_minimum_size = Vector2(100, 26)
	l1.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row1.add_child(_menu_button("−", _on_sens_minus, 40.0))
	lbl_sens = _label(row1, "100%", Vector2(0, 0), Vector2(48, 26), 13, Color(0.95, 0.9, 0.78, 0.95), HORIZONTAL_ALIGNMENT_CENTER)
	lbl_sens.custom_minimum_size = Vector2(48, 26)
	lbl_sens.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row1.add_child(_menu_button("+", _on_sens_plus, 40.0))
	# яркость
	var row2 := HBoxContainer.new()
	row2.add_theme_constant_override("separation", 6)
	vb.add_child(row2)
	var l2 := _label(row2, "Яркость", Vector2(0, 0), Vector2(100, 26), 13, Color(0.86, 0.82, 0.72, 0.95))
	l2.custom_minimum_size = Vector2(100, 26)
	l2.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row2.add_child(_menu_button("−", _on_bright_minus, 40.0))
	lbl_bright = _label(row2, "100%", Vector2(0, 0), Vector2(48, 26), 13, Color(0.95, 0.9, 0.78, 0.95), HORIZONTAL_ALIGNMENT_CENTER)
	lbl_bright.custom_minimum_size = Vector2(48, 26)
	lbl_bright.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row2.add_child(_menu_button("+", _on_bright_plus, 40.0))
	btn_filter = _menu_button("Кинофильтр (V): вкл", _on_filter_pressed)
	vb.add_child(btn_filter)
	_label(pause_root, "Esc — вернуться в игру  •  ЛКМ — выбор пункта", Vector2(0, 452), Vector2(854, 16), 11, Color(0.78, 0.74, 0.64, 0.65), HORIZONTAL_ALIGNMENT_CENTER)


func _open_pause(force := false) -> void:
	if pause_open or (_auto and not force) or _lift_traveling:
		return
	pause_open = true
	ui_open = true
	_ui_mode = "pause"
	pause_root.visible = true
	prompt_label.visible = false
	if btn_load != null:
		btn_load.disabled = not FileAccess.file_exists(SAVE_PATH)
	_refresh_settings_ui()
	_set_hud_visible(false)
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	_play_sfx("click", -12.0, 0.9)


func _close_pause() -> void:
	if not pause_open:
		return
	pause_open = false
	pause_root.visible = false
	ui_open = false
	_ui_mode = ""
	_set_hud_visible(true)
	_save_settings()
	if not _auto:
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)


func _on_resume_pressed() -> void:
	_close_pause()


func _on_save_pressed() -> void:
	if _save_game():
		_show_toast("Игра сохранена")
	else:
		_show_toast("Не удалось сохранить")
	if btn_load != null:
		btn_load.disabled = false


func _on_load_pressed() -> void:
	if _load_game():
		_close_pause()
		_show_toast("Игра загружена")
	else:
		_show_toast("Сохранение не найдено или повреждено")


func _on_newgame_pressed() -> void:
	_close_pause()
	_new_game()


func _on_quit_pressed() -> void:
	get_tree().quit()


func _on_sens_minus() -> void:
	_sens = clampf(snappedf(_sens - 0.1, 0.1), 0.3, 3.0)
	_apply_settings()


func _on_sens_plus() -> void:
	_sens = clampf(snappedf(_sens + 0.1, 0.1), 0.3, 3.0)
	_apply_settings()


func _on_bright_minus() -> void:
	_bright = clampf(snappedf(_bright - 0.1, 0.1), 0.6, 1.6)
	_apply_settings()


func _on_bright_plus() -> void:
	_bright = clampf(snappedf(_bright + 0.1, 0.1), 0.6, 1.6)
	_apply_settings()


func _on_filter_pressed() -> void:
	if post_rect != null:
		post_rect.visible = not post_rect.visible
	_apply_settings()


func _refresh_settings_ui() -> void:
	if lbl_sens != null:
		lbl_sens.text = "%d%%" % int(round(_sens * 100.0))
	if lbl_bright != null:
		lbl_bright.text = "%d%%" % int(round(_bright * 100.0))
	if btn_filter != null:
		btn_filter.text = "Кинофильтр (V): " + ("вкл" if (post_rect == null or post_rect.visible) else "выкл")


func _apply_settings() -> void:
	if player != null:
		player.mouse_sens = player.MOUSE_SENS * _sens
	if _world_env != null:
		_world_env.tonemap_exposure = 1.05 * _bright
	_refresh_settings_ui()
	_save_settings()


func _save_settings() -> void:
	var f := FileAccess.open(SETTINGS_PATH, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(JSON.stringify({"sens": _sens, "bright": _bright, "filter": (post_rect == null or post_rect.visible)}))
	f.close()


func _load_settings() -> void:
	if FileAccess.file_exists(SETTINGS_PATH):
		var f := FileAccess.open(SETTINGS_PATH, FileAccess.READ)
		if f != null:
			var d = JSON.parse_string(f.get_as_text())
			f.close()
			if typeof(d) == TYPE_DICTIONARY:
				_sens = clampf(float(d.get("sens", 1.0)), 0.3, 3.0)
				_bright = clampf(float(d.get("bright", 1.0)), 0.6, 1.6)
				if d.has("filter") and post_rect != null:
					post_rect.visible = bool(d["filter"])
	if player != null:
		player.mouse_sens = player.MOUSE_SENS * _sens
	if _world_env != null:
		_world_env.tonemap_exposure = 1.05 * _bright
	_refresh_settings_ui()


func _save_game() -> bool:
	var st := {
		"v": 1,
		"pos": player.save_position(),
		"yaw": player.yaw,
		"pitch": player.pitch,
		"flash": player.flashlight.visible,
		"notes": [],
		"bulbs": [],
		"tvs": [],
		"radios": [],
		"apt_doors": [],
		"entrances": entry_set.snapshot() if entry_set else [],
	}
	for nt in notes:
		st["notes"].append(bool(nt["read"]))
	for lb in fx_bulbs:
		st["bulbs"].append(bool(lb["on"]))
	for tv in fx_tvs:
		st["tvs"].append(bool(tv["on"]))
	for rd in fx_radios:
		st["radios"].append(bool(rd["on"]))
	for dr in apt_doors:
		st["apt_doors"].append(bool(dr["open"]))
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(st))
	f.close()
	return true


func _load_game() -> bool:
	if not FileAccess.file_exists(SAVE_PATH):
		return false
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if f == null:
		return false
	var st = JSON.parse_string(f.get_as_text())
	f.close()
	if typeof(st) != TYPE_DICTIONARY:
		return false
	player.noclip = false
	var pos = st.get("pos", null)
	if typeof(pos) == TYPE_ARRAY and pos.size() == 3:
		player.global_position = Vector3(float(pos[0]), float(pos[1]), float(pos[2]))
	player.velocity = Vector3.ZERO
	player.yaw = float(st.get("yaw", 0.0))
	player.pitch = float(st.get("pitch", 0.0))
	player.rotation.y = player.yaw
	if player.camera != null:
		player.camera.rotation.x = player.pitch
	player.flashlight.visible = bool(st.get("flash", false))
	var na = st.get("notes", [])
	if typeof(na) == TYPE_ARRAY:
		for i in range(min(notes.size(), na.size())):
			notes[i]["read"] = bool(na[i])
	var ba = st.get("bulbs", [])
	if typeof(ba) == TYPE_ARRAY:
		for i in range(min(fx_bulbs.size(), ba.size())):
			_set_lamp(i, bool(ba[i]), false)
	var ta = st.get("tvs", [])
	if typeof(ta) == TYPE_ARRAY:
		for i in range(min(fx_tvs.size(), ta.size())):
			_set_tv(i, bool(ta[i]), false)
	var ra = st.get("radios", [])
	if typeof(ra) == TYPE_ARRAY:
		for i in range(min(fx_radios.size(), ra.size())):
			_set_radio(i, bool(ra[i]), false)
	if entry_set:
		entry_set.restore(st.get("entrances", []))
	var da = st.get("apt_doors", [])
	if typeof(da) == TYPE_ARRAY:
		for i in range(min(apt_doors.size(), da.size())):
			apt_doors[i]["open"] = bool(da[i])
			apt_doors[i]["t"] = 1.0 if bool(da[i]) else 0.0
			apt_doors[i]["cur"] = float(apt_doors[i]["t"])
			apt_doors[i]["pivot"].rotation.y = float(apt_doors[i]["open_ang"]) * float(apt_doors[i]["cur"])
	# лифты: по умолчанию на 1-м; если игрок сохранён у лифта/в кабине — открыть его на нужном этаже
	for L in lifts:
		L["floor"] = 1
		L["door_target"] = 0.0
		L["timer"] = 0.0
		L["event"] = ""
	var ppos: Vector3 = player.global_position
	for k in range(lifts.size()):
		if absf(ppos.x - float(LIFT_WALLS[k])) < .89 and absf(ppos.z - LIFT_ZC+.5) < 1.28:
			lifts[k]["floor"] = clampi(int(round((ppos.y - 0.9) / 3.3)) + 1, 1, 7)
			lifts[k]["door_target"] = 1.0
	_apply_lift_doors(true)
	_intro_t = 0.0
	if intro_label != null:
		intro_label.visible = false
	return true


func _new_game() -> void:
	player.noclip = false
	for i in range(fx_bulbs.size()):
		_set_lamp(i, bool(fx_bulbs[i]["init"]), false)
	for i in range(fx_tvs.size()):
		_set_tv(i, bool(fx_tvs[i]["init"]), false)
	for i in range(fx_radios.size()):
		_set_radio(i, bool(fx_radios[i]["init"]), false)
	for nt in notes:
		nt["read"] = false
	for dr in apt_doors:
		dr["open"] = true
		dr["t"] = 1.0
		dr["cur"] = 1.0
		dr["pivot"].rotation.y = float(dr["open_ang"])
	for L in lifts:
		L["floor"] = 1
		L["door_target"] = 0.0
		L["timer"] = 0.0
		L["event"] = ""
	_apply_lift_doors(true)
	if lift_fade != null:
		lift_fade.color = Color(0.0, 0.0, 0.0, 0.0)
	if lift_ui != null:
		lift_ui.visible = false
	player.place_eye(START_EYE, START_TARGET)
	if entry_set:
		entry_set.restore([])
	player.flashlight.visible = false
	_intro_t = 0.0
	if FileAccess.file_exists(SAVE_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE_PATH))
	_start_intro()
	_show_toast("Новая игра")


func _start_intro() -> void:
	if intro_label == null:
		return
	_intro_t = INTRO_TIME
	intro_label.visible = true
	intro_label.modulate = Color(1.0, 1.0, 1.0, 0.0)


# ============================================================================ ЛИФТЫ (5 подъездов, кнопки 1–7)
func _lift_front_eye(k: int, floor: int) -> Vector3:
	return Vector3(float(LIFT_WALLS[k]), float(floor - 1) * LIFT_FLOOR_H + 1.62, LIFT_ZC+1.10)


func _lift_look_target(k: int, floor: int) -> Vector3:
	return Vector3(float(LIFT_WALLS[k]), float(floor - 1) * LIFT_FLOOR_H + 1.42, LIFT_ZC)


func _lift_doors_cur(k: int, floor: int) -> float:
	for dw in lift_doorways:
		if int(dw["idx"]) == k and int(dw["floor"]) == floor:
			return float(dw["cur"])
	return 0.0


func _build_lifts() -> void:
	var dm := StandardMaterial3D.new()
	dm.albedo_color = Color("787c70")
	dm.normal_enabled = true
	dm.normal_texture = preload("res://assets/finish/paint_normal.png")
	dm.normal_scale = .37
	dm.metallic = 0.38
	dm.roughness = 0.5
	var leaf_mesh := BoxMesh.new()
	leaf_mesh.size = Vector3(LIFT_DOOR_W, LIFT_DOOR_H, .05)
	var blk_shape := BoxShape3D.new()
	blk_shape.size = Vector3(LIFT_DOOR_W * 2.0, 2.16, .14)
	for k in range(N_CORES):
		var wx: float = float(LIFT_WALLS[k])
		lifts.append({"idx": k, "floor": 1, "door_target": 0.0, "timer": 0.0, "event": ""})
		var xd := LIFT_ZC-.07

		for fl in range(1, 8):
			var fy: float = float(fl - 1) * LIFT_FLOOR_H
			var lleaf := MeshInstance3D.new()
			lleaf.mesh = leaf_mesh
			lleaf.material_override = dm
			lleaf.position = Vector3(wx - LIFT_DOOR_W * 0.5, fy + 1.06, xd)
			add_child(lleaf)
			var rleaf := MeshInstance3D.new()
			rleaf.mesh = leaf_mesh
			rleaf.material_override = dm
			rleaf.position = Vector3(wx + LIFT_DOOR_W * 0.5, fy + 1.06, xd)
			add_child(rleaf)
			var body := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			cs.shape = blk_shape
			body.position = Vector3(wx, fy + 1.06, LIFT_ZC)
			body.add_child(cs)
			add_child(body)
			lift_doorways.append({"idx": k, "floor": fl, "l": lleaf, "r": rleaf, "cs": cs, "cur": 0.0})
			# кнопка вызова снаружи (на стене кабины справа от портала)
			interactives.append({"kind": "lift_call", "pos": Vector3(wx+.683, fy+1.34, LIFT_ZC+.067),
				"r": 0.13, "maxd": 2.3, "idx": lift_targets.size(), "name": "Кнопка вызова лифта"})
			lift_targets.append({"kind": "lift_call", "idx": k, "floor": fl})
			# пульт с кнопками этажей внутри ниши кабины
			interactives.append({"kind": "lift_panel", "pos": Vector3(wx+.48,fy+1.30,LIFT_ZC-1.48),
				"r": 0.24, "maxd": 1.8, "idx": lift_targets.size(), "name": "Кнопки лифта"})
			lift_targets.append({"kind": "lift_panel", "idx": k, "floor": fl})
	_apply_lift_doors(true)


func _apply_lift_doors(snap := false) -> void:
	for dw in lift_doorways:
		var L: Dictionary = lifts[int(dw["idx"])]
		var open: bool = int(L["floor"]) == int(dw["floor"]) and float(L["door_target"]) > 0.5
		if snap:
			dw["cur"] = 1.0 if open else 0.0
		var c: float = float(dw["cur"])
		var e := c * c * (3.0 - 2.0 * c)
		var off: float = e * .45
		var cx := float(ENTR_XS[dw["idx"]])
		dw["l"].position.x = cx - LIFT_DOOR_W * 0.5 - off
		dw["r"].position.x = cx + LIFT_DOOR_W * 0.5 + off
		dw["cs"].disabled = c > 0.35
	# бумажки «ЛИФТ РАБОТАЕТ» на створках 1-го этажа видны, только пока двери закрыты
	for k in range(N_CORES):
		var ni: int = LIFT_NOTE_BASE + k
		if ni < notes.size():
			notes[ni]["node"].visible = int(lifts[k]["floor"]) == 1 and _lift_doors_cur(k, 1) < 0.12


func _lift_force(k: int, floor: int, open: bool) -> void:
	var L: Dictionary = lifts[k]
	L["floor"] = floor
	L["door_target"] = 1.0 if open else 0.0
	L["timer"] = 0.0
	L["event"] = ""
	_apply_lift_doors(true)


func _player_in_lift_doorway(k: int, floor: int) -> bool:
	var fy: float = float(floor - 1) * LIFT_FLOOR_H
	var pp: Vector3 = player.global_position
	return absf((pp.y - 0.9) - fy) < 1.6 and absf(pp.z-LIFT_ZC) < .54 and absf(pp.x-float(ENTR_XS[k])) < .8


func _on_lift_call(k: int, floor: int) -> void:
	var L: Dictionary = lifts[k]
	if str(L["event"]) != "":
		return
	if int(L["floor"]) == floor:
		if float(L["door_target"]) > 0.5:
			if _player_in_lift_doorway(k, floor):
				_show_toast("Сначала отойдите от дверей лифта")
				return
			L["door_target"] = 0.0
			_play_sfx("lift_doors", -10.0, 0.95)
		else:
			L["door_target"] = 1.0
			_play_sfx("lift_doors", -10.0, 1.0)
			_play_sfx("lift_ding", -11.0, 1.0)
	else:
		# вызов кабины с другого этажа: створки закрываются, кабина «приезжает» и открывается
		L["door_target"] = 0.0
		L["floor"] = floor
		L["timer"] = 0.9
		L["event"] = "arrive"
		_play_sfx("lift_doors", -13.0, 0.9)
		_play_sfx("lift_move", -12.0, 1.1)
	_play_sfx("click", -9.0, 1.0)


func _on_lift_panel(k: int, floor: int) -> void:
	var L: Dictionary = lifts[k]
	if int(L["floor"]) != floor or float(L["door_target"]) < 0.5 or _lift_doors_cur(k, floor) < 0.65:
		_show_toast("Лифт не на этом этаже")
		return
	_open_lift_ui(k, floor)


func _build_lift_ui() -> void:
	var ll := CanvasLayer.new()
	ll.layer = 16
	add_child(ll)
	lift_fade = ColorRect.new()
	lift_fade.anchor_right = 1.0
	lift_fade.anchor_bottom = 1.0
	lift_fade.color = Color(0.0, 0.0, 0.0, 0.0)
	lift_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ll.add_child(lift_fade)
	lift_ui = Control.new()
	lift_ui.anchor_right = 1.0
	lift_ui.anchor_bottom = 1.0
	lift_ui.mouse_filter = Control.MOUSE_FILTER_STOP
	lift_ui.visible = false
	ll.add_child(lift_ui)
	var dim := ColorRect.new()
	dim.anchor_right = 1.0
	dim.anchor_bottom = 1.0
	dim.color = Color(0.012, 0.014, 0.024, 0.6)
	lift_ui.add_child(dim)
	var panel := ColorRect.new()
	panel.position = Vector2(212, 146)
	panel.size = Vector2(430, 196)
	panel.color = Color(0.030, 0.035, 0.050, 0.95)
	lift_ui.add_child(panel)
	_label(lift_ui, "ЛИФТ", Vector2(0, 156), Vector2(854, 28), 22, Color(0.95, 0.84, 0.58, 0.98), HORIZONTAL_ALIGNMENT_CENTER)
	lift_ui_title = _label(lift_ui, "", Vector2(0, 188), Vector2(854, 16), 11, Color(0.74, 0.70, 0.60, 0.9), HORIZONTAL_ALIGNMENT_CENTER)
	var hb := HBoxContainer.new()
	hb.position = Vector2(246, 226)
	hb.add_theme_constant_override("separation", 6)
	lift_ui.add_child(hb)
	for k in range(1, 8):
		var b := _menu_button(str(k), _on_lift_floor_chosen.bind(k), 40.0)
		b.custom_minimum_size = Vector2(42, 38)
		hb.add_child(b)
		lift_ui_buttons.append(b)
	var cb := _menu_button("Отмена", _close_lift_ui, 120.0)
	cb.position = Vector2(367, 286)
	lift_ui.add_child(cb)
	_label(lift_ui, "1–7 или мышь — выбор этажа  •  Esc — отмена", Vector2(0, 452), Vector2(854, 16), 11, Color(0.78, 0.74, 0.64, 0.65), HORIZONTAL_ALIGNMENT_CENTER)


func _open_lift_ui(k: int, floor: int) -> void:
	lift_ui_side = k
	lift_ui_floor = floor
	if lift_ui_title != null:
		lift_ui_title.text = "ВЫ НА %d ЭТАЖЕ  •  КУДА ЕДЕМ?" % floor
	for i in range(lift_ui_buttons.size()):
		lift_ui_buttons[i].disabled = (i + 1) == floor
	if lift_ui != null:
		lift_ui.visible = true
	ui_open = true
	_ui_mode = "lift_ui"
	prompt_label.visible = false
	_play_sfx("click", -10.0, 1.0)
	if not _auto:
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)


func _close_lift_ui() -> void:
	if lift_ui != null:
		lift_ui.visible = false
	ui_open = false
	_ui_mode = ""
	if not _auto:
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)


func _on_lift_floor_chosen(fl: int) -> void:
	if _ui_mode != "lift_ui":
		return
	if fl == lift_ui_floor:
		_close_lift_ui()
		_show_toast("Вы уже на этом этаже")
		return
	var ki := lift_ui_side
	_close_lift_ui()
	_lift_travel(ki, fl)


func _fade_to(a: float, dur: float) -> void:
	if lift_fade == null:
		return
	var a0: float = lift_fade.color.a
	var t := 0.0
	while t < dur:
		await get_tree().process_frame
		t += get_process_delta_time()
		lift_fade.color = Color(0.0, 0.0, 0.0, lerpf(a0, a, clampf(t / maxf(dur, 0.001), 0.0, 1.0)))
	lift_fade.color = Color(0.0, 0.0, 0.0, a)


func _lift_travel(k: int, target: int) -> void:
	if _lift_traveling:
		return
	var L: Dictionary = lifts[k]
	_lift_traveling = true
	ui_open = true
	L["timer"] = 0.0
	L["event"] = ""
	L["door_target"] = 0.0
	_play_sfx("lift_doors", -9.0, 0.95)
	await _wait_secs(0.62)
	await _fade_to(1.0, 0.32)
	_play_sfx("lift_move", -6.0, 1.0)
	await _wait_secs(1.45)
	L["floor"] = target
	player.place_eye(_lift_look_target(k,target)+Vector3(0,.20,-.77),_lift_front_eye(k,target))
	player.velocity = Vector3.ZERO
	await _wait_secs(0.12)
	_play_sfx("lift_ding", -8.0, 1.0)
	L["door_target"] = 1.0
	_play_sfx("lift_doors", -10.0, 1.02)
	await _wait_secs(0.42)
	await _fade_to(0.0, 0.32)
	_lift_traveling = false
	ui_open = false
	_show_toast("Этаж %d" % target)


# ============================================================================ ДВЕРИ КВАРТИР (створки на петлях)
func _build_apt_doors(jd: Dictionary) -> void:
	var tex: Texture2D = null
	if ResourceLoader.exists("res://assets/house/dom_stalinka_tex_wood_dark.png"):
		tex = load("res://assets/house/dom_stalinka_tex_wood_dark.png")
	var dmat := StandardMaterial3D.new()
	dmat.albedo_color = Color(0.88, 0.83, 0.74)      # светлые «MiSide»-двери с филёнками
	if tex != null:
		dmat.albedo_texture = tex
		dmat.uv1_triplanar = true
		dmat.uv1_scale = Vector3(1.2, 1.2, 1.2)
	dmat.roughness = 0.45
	var pmat := StandardMaterial3D.new()
	pmat.albedo_color = Color(0.95, 0.91, 0.83)
	if tex != null:
		pmat.albedo_texture = tex
		pmat.uv1_triplanar = true
		pmat.uv1_scale = Vector3(1.2, 1.2, 1.2)
	pmat.roughness = 0.4
	var hmat := StandardMaterial3D.new()
	hmat.albedo_color = Color(0.82, 0.64, 0.30)      # латунные ручки
	hmat.metallic = 0.75
	hmat.roughness = 0.3
	var leaf_mesh := BoxMesh.new()
	leaf_mesh.size = Vector3(0.90, 2.0, 0.045)
	var panel_mesh := BoxMesh.new()
	panel_mesh.size = Vector3(0.60, 0.68, 0.018)
	var handle_mesh := BoxMesh.new()
	handle_mesh.size = Vector3(0.10, 0.035, 0.075)
	var shape := BoxShape3D.new()
	shape.size = Vector3(0.90, 2.0, 0.06)
	for dd in jd.get("apt_doors", []):
		var x0: float = float(dd[0])
		var x1: float = float(dd[1])
		var sd: int = int(dd[2])          # -1 север (z<0), +1 юг (z>0)
		var num: int = int(dd[3])
		var fl: int = int((num - 1) / 15) + 1      # 15 квартир на этаже (сквозная нумерация)
		var fy: float = float(fl - 1) * 3.3
		var z_in: float = float(sd) * 1.38
		var open_ang: float = deg_to_rad(97.0) * (1.0 if sd < 0 else -1.0)
		var pivot := Node3D.new()
		pivot.position = Vector3(x0 + 0.02, fy, z_in)
		add_child(pivot)
		var leaf := MeshInstance3D.new()
		leaf.mesh = leaf_mesh
		leaf.material_override = dmat
		leaf.position = Vector3(0.45, 1.02, 0.0)
		pivot.add_child(leaf)
		# филёнки (объёмные панели) с обеих сторон полотна
		for pan_y in [1.47, 0.55]:
			for pan_z in [0.030, -0.030]:
				var pan := MeshInstance3D.new()
				pan.mesh = panel_mesh
				pan.material_override = pmat
				pan.position = Vector3(0.45, pan_y, pan_z)
				pan.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				pivot.add_child(pan)
		for zoff in [0.058, -0.058]:
			var hnd := MeshInstance3D.new()
			hnd.mesh = handle_mesh
			hnd.material_override = hmat
			hnd.position = Vector3(0.82, 1.02, zoff)
			pivot.add_child(hnd)
		var body := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		cs.shape = shape
		cs.position = Vector3(0.45, 1.02, 0.0)
		body.add_child(cs)
		pivot.add_child(body)
		pivot.rotation.y = open_ang
		var di := apt_doors.size()
		apt_doors.append({"pivot": pivot, "open": true, "t": 1.0, "cur": 1.0, "open_ang": open_ang, "num": num,
			"x": (x0 + x1) * 0.5, "z": z_in, "fy": fy, "fl": fl, "sd": sd})
		interactives.append({"kind": "door", "pos": Vector3((x0 + x1) * 0.5, fy + 1.12, z_in - float(sd) * 0.04),
			"r": 0.52, "maxd": 2.5, "idx": di, "name": "Дверь"})


func _toggle_door(idx: int) -> void:
	if idx < 0 or idx >= apt_doors.size():
		return
	var dr: Dictionary = apt_doors[idx]
	if bool(dr["open"]):
		# не закрывать дверь, если игрок стоит в проёме
		var pp: Vector3 = player.global_position
		if absf((pp.y - 0.9) - float(dr["fy"])) < 1.6 and absf(pp.x - float(dr["x"])) < 0.66 and absf(pp.z - float(dr["z"])) < 0.62:
			_show_toast("Не закрыть: вы стоите в проёме")
			return
		dr["open"] = false
		dr["t"] = 0.0
	else:
		dr["open"] = true
		dr["t"] = 1.0
	_play_sfx("creak_%d" % randi_range(1, 3), -12.0, randf_range(0.82, 1.18))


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
	# 0. старт игры: комната ГГ (кв. 77, 6-й этаж, подъезд 1) — за компьютером
	await _wait_frames(6)
	await _capture("00_start_pk.png")
	# 1. двор, вид на дом (длинный 5-подъездный корпус 90×20)
	await _take("01_dvor.png", Vector3(10.0, 2.0, 31.0), Vector3(-2.0, 10.5, 0.0), false)
	# 2. подъезд № 2 снаружи (синяя табличка над козырьком, окна лестничной клетки)
	await _take("02_podezd.png", Vector3(-23.0, 1.78, 16.4), Vector3(-24.144, 2.45, 10.0), false)
	# 3. фасад между подъездами: граффити «ЦОЙ ЖИВ» на рустованном 1-м этаже
	await _take("03_fasade_graffiti.png", Vector3(-15.25, 1.95, 15.4), Vector3(-15.25, 1.55, 10.0), false)
	# 4. вестибюль подъезда 1: лифт, граффити рядом, электрощиток
	await _take("04_vestibul_lift.png", Vector3(-41.6, 1.62, 2.1), Vector3(-39.44, 1.42, 3.75), true)
	# 5. листок «ЛИФТ РАБОТАЕТ» на двери лифта (крупно, фонарик приглушён)
	player.flashlight.light_energy = 2.2
	await _take("05_lift_paper.png", Vector3(-41.02, 1.58, 2.92), Vector3(-39.44, 1.50, 3.36), true)
	player.flashlight.light_energy = 5.0
	# 6. вестибюль: почтовые ящики на южной стене
	await _take("06_vestibul_mail.png", Vector3(-40.3, 1.62, 7.2), Vector3(-40.3, 1.34, 9.49), true)
	# 7. коридор 1-го этажа (крыло подъезда 1): записка, граффити, бутылка, свет из-под дверей
	await _take("07_koridor1.png", Vector3(-38.6, 1.62, 0.0), Vector3(-27.4, 1.52, 0.0), true)
	# 8. диалог с NPC района (алкаш Толя у гаражей)
	player.place_eye(Vector3(-31.4, 1.40, 15.5), Vector3(-34.2, 0.65, 18.15))
	player.flashlight.visible = true
	await _wait_frames(6)
	_talk_to_npc(0)
	await _wait_frames(14)
	await _capture("08_dialog_npc.png")
	_close_dialogue()
	# 9. записка (открытый лист)
	_open_note(1)
	await _wait_frames(8)
	await _capture("09_zapiska.png")
	_close_note()
	# 10. пожарный щит в коридоре 1-го этажа (крыло 1, свободный пролёт северной стены)
	await _take("10_pozharnyy_shchit.png", Vector3(-12.75, 1.62, 0.10), Vector3(-15.25, 1.50, -0.93), true)
	# 11. граффити «ВЫХОДА НЕТ» на южной стене коридора 1-го этажа (крыло 4)
	await _take("11_graffiti_koridor.png", Vector3(36.4, 1.62, -0.05), Vector3(39.07, 1.90, 0.993), true)
	# 12. порог комнаты ГГ (6-й этаж, подъезд 1)
	await _take("12_dver_gg.png", Vector3(-28.091, 18.12, 4.25), Vector3(-28.091, 17.95, 5.30), false)
	# 13. комната ГГ — вид от двери
	await _take("13_komnata.png", Vector3(-28.021, 18.12, 5.42), Vector3(-30.221, 17.54, 8.00), false)
	# 14. комната ГГ — угол (шкаф, полка, кровать)
	await _take("14_komnata_ugol.png", Vector3(-31.121, 18.12, 8.12), Vector3(-29.091, 17.62, 6.15), false)
	# 15. коридор 4-го этажа (крыло 1, с фонариком, видна записка на стене)
	await _take("15_koridor4.png", Vector3(-38.4, 11.52, 0.0), Vector3(-28.0, 11.42, 0.0), true)
	# 16. лестница, кабина подъезда 1, 1-й этаж
	await _take("16_lestnica.png", Vector3(-37.5, 1.68, 0.12), Vector3(-43.8, 1.30, 0.25), true)
	# 17. лестничная кабина 2-го этажа: номер этажа на стене у лифта, перила
	player.flashlight.light_energy = 2.4
	await _take("17_lestnica_2etazh.png", Vector3(-42.3, 4.92, -2.25), Vector3(-39.42, 5.28, -1.95), true)
	# 18. коридор 2-го этажа: табличка с номером квартиры у двери (крупно)
	await _take("18_koridor2_nomera.png", Vector3(-35.75, 4.88, -0.25), Vector3(-36.675, 4.86, -0.99), true)
	# 19. мусоропровод в лестничной кабине 2-го этажа
	player.flashlight.light_energy = 3.2
	await _take("19_musoroprovod.png", Vector3(-41.15, 4.92, 3.25), Vector3(-44.35, 4.60, 4.65), true)
	# 20. радиатор и бутылки на подоконнике торцевого окна (лестничная кабина 3-го этажа)
	await _take("20_radiator_okno.png", Vector3(-42.15, 8.22, -1.55), Vector3(-44.35, 7.55, -2.90), true)
	# 21. район: двор целиком
	await _take("21_dvor_rayon.png", Vector3(30.0, 2.8, 17.0), Vector3(-8.0, 0.8, 25.0), false)
	# 22. магазин «ШЕСТЁРОЧКА» (дальше по улице: x≈102..116; камера со стороны парковки)
	await _take("22_shesterochka.png", Vector3(96.0, 2.4, 14.8), Vector3(102.0, 2.7, 14.9), false)
	# 23. ларёк «ПИВО» у подъезда 2
	player.flashlight.light_energy = 3.8
	await _take("23_kiosk_pivo.png", Vector3(-16.2, 2.05, 11.9), Vector3(-20.25, 1.30, 14.3), true)
	# 24. мусорная площадка у южного выезда
	await _take("24_musorka.png", Vector3(16.0, 2.1, 20.4), Vector3(25.3, 0.7, 22.4), true)
	# 25. детская площадка в глубине двора
	await _take("25_ploshchadka.png", Vector3(2.0, 2.1, 13.0), Vector3(9.0, 0.7, 17.5), true)
	# 26. гаражи вдоль юго-западного забора и разобранная машина
	await _take("26_garazhi.png", Vector3(-9.0, 2.1, 15.0), Vector3(-27.5, 1.2, 21.2), true)
	player.flashlight.light_energy = 5.0
	# 27. вид через дорогу: панельки спального района
	await _take("27_panelki.png", Vector3(-3.0, 2.6, 17.5), Vector3(6.0, 8.0, 54.0), false)
	# 28. путь к магазину: улица с фонарями, остановкой и деревьями, впереди — огни «ШЕСТЁРОЧКИ»
	await _take("28_put_k_magazinu.png", Vector3(64.0, 2.1, 15.6), Vector3(102.0, 2.7, 15.0), false)
	# 29. лифт 7-го этажа (подъезд 1): створки разъехались, тёмная кабина с красным отсветом (точка прибытия)
	_lift_force(0, 7, true)
	await _wait_frames(2)
	await _take("29_lift_7etazh.png", Vector3(-41.6, 21.42, 2.1), Vector3(-39.44, 21.22, 3.75), false)
	_lift_force(0, 1, false)
	# 30. 6-й этаж: «666» на стене коридора рядом с дверью квартиры ГГ
	player.flashlight.light_energy = 3.6
	await _take("30_666_koridor.png", Vector3(-36.0, 18.12, 0.15), Vector3(-33.5, 18.42, 0.993), true)
	# 31. 6-й этаж: «6» + приписанное «66» на стене лестничной кабины
	player.flashlight.light_energy = 2.4
	await _take("31_666_lestnica.png", Vector3(-41.4, 18.12, -2.2), Vector3(-39.42, 18.55, -2.45), true)
	# 32. 6-й этаж: лифт ГГ — красное «66» на панели вызова
	player.flashlight.light_energy = 3.6
	await _take("32_lift_6etazh.png", Vector3(-41.6, 18.12, 2.1), Vector3(-39.44, 17.88, 3.55), true)
	# 33. 6-й этаж: дверь квартиры ГГ с табличкой «77»
	player.flashlight.light_energy = 2.2
	await _take("33_dver_77.png", Vector3(-37.85, 18.12, -0.45), Vector3(-38.63, 18.03, 0.99), true)
	player.flashlight.light_energy = 5.0
	# 34. квартира № 1 (северная малая, 2-комн. «малогабаритка» T7, 1-й этаж, подъезд 1)
	await _take("34_kvartira_T7_malogabaritka.png", Vector3(-34.5, 1.62, -5.55), Vector3(-34.5, 1.00, -8.9), false)
	# 35. квартира № 2 (южная большая 3-комн. T4, 1-й этаж, подъезд 1 — под квартирой ГГ)
	await _take("35_kvartira_T4_komnata.png", Vector3(-33.4, 1.62, 5.55), Vector3(-33.4, 1.00, 9.0), false)
	# 36. квартира ГГ (№ 77): вторая жилая комната (слева от комнаты с ПК)
	await _take("36_kvartira_GG_vtoraya.png", Vector3(-37.2, 18.12, 5.7), Vector3(-37.2, 17.5, 9.0), false)
	# 37. коридор 2-го этажа: тёплый свет из-под дверей квартир (полоска + пятно на полу)
	await _take("37_koridor_svet_iz_dverey.png", Vector3(-29.3, 4.92, 0.25), Vector3(-33.3, 4.25, -0.95), false)
	# 38. квартира № 4 (1-комн. «малосемейка» T6, 1-й этаж, подъезд 2): включённый телевизор
	await _take("38_kvartira_tv.png", Vector3(-17.6, 1.60, -7.6), Vector3(-15.85, 0.85, -5.6), false)
	# 39. почтовые ящики в вестибюле подъезда 1: открытое письмо из ящика № 7
	player.place_eye(Vector3(-40.3, 1.62, 8.2), Vector3(-40.5, 1.36, 9.42))
	player.flashlight.visible = true
	await _wait_frames(8)
	for it in interactives:
		if str(it["kind"]) == "mailbox" and int(it["num"]) == 7:
			_open_mailbox(it)
			break
	await _wait_frames(10)
	await _capture("39_pochta_yashchik.png")
	_close_note()
	# 40. меню паузы (Esc): продолжить / сохранить / загрузить / новая игра / настройки
	_open_pause(true)
	await _wait_frames(6)
	await _capture("40_menu_pauzy.png")
	_close_pause()
	# --- кадры района и NPC ---
	player.flashlight.light_energy = 5.0
	# 41. улица к «Шестёрочке»: фонари, разметка, дома
	await _take("41_ulica_k_magazinu.png", Vector3(74.0, 2.0, 17.2), Vector3(104.0, 2.6, 14.8), false)
	# 42. автобусная остановка на южном тротуаре (бомж в капюшоне, граффити)
	player.flashlight.light_energy = 2.8
	await _take("42_ostanovka.png", Vector3(51.8, 1.75, 41.6), Vector3(58.6, 1.0, 47.6), true)
	# 43. алкаш Толя у гаражей
	player.flashlight.light_energy = 3.8
	await _take("43_npc_alkash_tolya.png", Vector3(-31.2, 1.40, 15.3), Vector3(-34.2, 0.65, 18.15), true)
	# 44. наркоман Тёмный в открытом гараже (камера правее разобранной машины)
	await _take("44_npc_junkie_temnyy.png", Vector3(-22.55, 1.35, 15.85), Vector3(-24.55, 0.62, 19.25), true)
	# 45. наркоман Костя на детской площадке (диалог)
	player.place_eye(Vector3(10.0, 1.40, 15.2), Vector3(12.35, 0.65, 17.55))
	player.flashlight.visible = true
	await _wait_frames(6)
	_talk_to_npc(3)
	await _wait_frames(14)
	await _capture("45_npc_kostya_dialog.png")
	_close_dialogue()
	# 46. подъезд № 1: синяя табличка «ПОДЪЕЗД 1» над козырьком
	await _take("46_podezd_1_tablichka.png", Vector3(-39.2, 1.55, 15.4), Vector3(-41.94, 3.30, 10.05), false)
	# 47. алкаш Гена у ларька «ПИВО»
	player.flashlight.light_energy = 3.6
	await _take("47_npc_alkash_gena.png", Vector3(-17.2, 1.40, 10.2), Vector3(-19.5, 0.62, 12.35), true)
	# 48. новый дом целиком: 5 подъездов, окна лестничных клеток над входами, трафареты грехов
	player.flashlight.light_energy = 5.0
	await _take("48_dom_5_podezdov.png", Vector3(-10.0, 3.6, 27.2), Vector3(-12.0, 9.5, 0.0), false)
	# 49. подъезд № 3 крупнее: табличка, козырёк, окна-вертикаль лестничной клетки
	await _take("49_podezd_3.png", Vector3(-2.6, 1.76, 17.2), Vector3(-6.348, 4.6, 10.0), false)
	# 50. балконы и лоджии на южном фасаде (вид снизу-сбоку)
	await _take("50_ballkony.png", Vector3(-17.6, 3.1, 23.5), Vector3(-17.2, 9.8, 10.0), false)
	# 51. алкаши Колян и Петрович у горящей бочки (у гаражей)
	await _take("51_bochka_alkashi.png", Vector3(-17.0, 1.5, 16.2), Vector3(-21.0, 0.55, 18.1), false)
	get_tree().quit()


func _run_bench() -> void:
	# Замер FPS (запуск без --headless): двор и коридор
	player.set_physics_process(false)
	player.place_eye(Vector3(-10.0, 3.6, 27.2), Vector3(-12.0, 9.5, 0.0))
	player.flashlight.visible = false
	await _wait_frames(30)
	var t := 0.0
	var n := 0
	while t < 5.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		n += 1
	print("BENCH yard avg_fps=", snappedf(float(n) / t, 0.1), " frames=", n)
	player.place_eye(Vector3(-38.6, 1.62, 0.0), Vector3(-27.4, 1.52, 0.0))
	player.flashlight.visible = true
	await _wait_frames(20)
	t = 0.0
	n = 0
	while t < 4.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		n += 1
	print("BENCH corridor avg_fps=", snappedf(float(n) / t, 0.1), " frames=", n)
	get_tree().quit()


func _wait_secs(sec: float) -> void:
	var t := 0.0
	while t < sec:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _run_autotest() -> void:
	_auto = true
	await _wait_secs(0.5)
	# T0: старт — в комнате ГГ за ПК (6-й этаж, кв. 77, подъезд 1); можно отойти от стола
	var ps: Vector3 = player.global_position
	player.fake_move = Vector2(0, 1)
	await _wait_secs(0.45)
	player.fake_move = Vector2.ZERO
	await _wait_secs(0.15)
	var pm: Vector3 = player.global_position
	print("TEST start_gg_pc pos=", ps, " feet_y=", snappedf(ps.y - 0.9, 0.01), " moved=", snappedf((pm - ps).length(), 0.01),
		" dz=", snappedf(pm.z - ps.z, 0.01), " on_floor=", player.is_on_floor())
	# T1: вход через подъезд № 1 (крыльцо, ступени, проём, вестибюль)
	player.place_eye(Vector3(-41.94, 1.19, 14.3), Vector3(-41.94, 1.0, 10.3))
	await _wait_secs(0.4)
	var p0: Vector3 = player.global_position
	player.fake_move = Vector2(0, -1)
	await _wait_secs(3.0)
	player.fake_move = Vector2.ZERO
	var p1: Vector3 = player.global_position
	print("TEST entry end=", p1, " feet_y=", snappedf(p1.y - 0.9, 0.01), " dz=", snappedf(p1.z - p0.z, 0.01), " floor=", player.is_on_floor())
	# T2: коридор 1-го этажа (крыло подъезда 1)
	player.place_eye(Vector3(-38.5, 1.62, 0.0), Vector3(10.0, 1.52, 0.0))
	await _wait_secs(0.3)
	player.fake_move = Vector2(0, -1)
	await _wait_secs(1.5)
	player.fake_move = Vector2.ZERO
	var p2: Vector3 = player.global_position
	print("TEST corridor end=", p2, " feet_y=", snappedf(p2.y - 0.9, 0.01), " dx=", snappedf(p2.x + 38.5, 0.01))
	await _core_ascent(0)

	# T5: с коридора 6-го этажа в прихожую квартиры ГГ (77) через открытую дверь
	player.place_eye(Vector3(-37.985, 18.12, 0.2), Vector3(-37.985, 17.95, 3.0))
	await _wait_secs(0.3)
	player.fake_move = Vector2(0, -1)
	await _wait_secs(1.6)
	player.fake_move = Vector2.ZERO
	var p5: Vector3 = player.global_position
	print("TEST gg_apartment end=", p5, " feet_y=", snappedf(p5.y - 0.9, 0.01), " z=", snappedf(p5.z, 0.01))
	await _core_ascent(2)

	# T7: атмосфера/интерактив: выключатель плафона, телевизор, счётчики фикстур
	if fx_bulbs.size() > 0:
		var lb: Dictionary = fx_bulbs[0]
		var was_on: bool = lb["on"]
		var l0: OmniLight3D = lb["light"]
		var e_on: float = (l0.light_energy if l0 != null else -1.0)
		_toggle_lamp(0)
		var e_off: float = (l0.light_energy if l0 != null else -1.0)
		_toggle_lamp(0)
		print("TEST fixture_lamp on=", was_on, " energy_on=", snappedf(e_on, 0.01), " energy_off=", snappedf(e_off, 0.01), " restored=", lb["on"])
	var n_tv_on := 0
	for tv in fx_tvs:
		if tv["on"]:
			n_tv_on += 1
	if fx_tvs.size() > 0:
		var tv0: Dictionary = fx_tvs[0]
		var b0: bool = tv0["on"]
		_toggle_tv(0)
		print("TEST fixture_tv ", b0, "->", tv0["on"], " emit=", snappedf(tv0["mat"].emission_energy_multiplier, 0.01), " playing=", (tv0["player"].playing if tv0["player"] != null else false))
		_toggle_tv(0)
	print("TEST fixtures lamps=", fx_bulbs.size(), " tvs=", fx_tvs.size(), " tv_on=", n_tv_on, " radios=", fx_radios.size(),
		" glows=", fx_glows.size(), " door_sounds=", _door_sounds.size(), " interactives=", interactives.size(), " mailboxes=", _mailboxes_count())
	var p_sw := ""
	var p_tv := ""
	for ii in range(interactives.size()):
		if str(interactives[ii]["kind"]) == "switch" and p_sw == "":
			p_sw = _prompt_for({"kind": "switch", "idx": ii})
		elif str(interactives[ii]["kind"]) == "tv" and p_tv == "":
			p_tv = _prompt_for({"kind": "tv", "idx": ii})
	print("TEST prompts |", p_sw, "|", p_tv, "|")
	# T8: сохранение/загрузка состояния (свет, позиция) через user://dom7_save.json
	if fx_bulbs.size() > 1:
		var bi2 := 1
		var saved_on: bool = bool(fx_bulbs[bi2]["on"])
		var test_pos := Vector3(-37.0, 17.4, 4.3)
		_set_lamp(bi2, not saved_on, false)
		player.global_position = test_pos
		player.yaw = 0.5
		player.pitch = -0.1
		if entry_set:
			entry_set.restore([1,0,-1,0,1])
		var ok_save: bool = _save_game()
		if entry_set:
			entry_set.restore([])
		_set_lamp(bi2, saved_on, false)
		player.global_position = Vector3(0.0, 0.9, 0.0)
		var ok_load: bool = _load_game()
		var restored: bool = ok_load and (bool(fx_bulbs[bi2]["on"]) == (not saved_on)) and player.global_position.distance_to(test_pos) < 0.01
		if entry_set:
			print("TEST saved_entries ",entry_set.snapshot())
		print("TEST save_load saved=", ok_save, " loaded=", ok_load, " restored=", restored)
		_set_lamp(bi2, saved_on, false)
		if FileAccess.file_exists(SAVE_PATH):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE_PATH))
	# T9: лифт подъезда 1: дверь закрыта/открыта, поездка 1 -> 3 этаж
	_lift_force(0, 1, true)
	player.place_eye(_lift_front_eye(0,1), _lift_look_target(0,1))
	await _wait_secs(0.15)
	await _lift_travel(0, 3)
	var pl: Vector3 = player.global_position
	print("TEST lift_travel end=", pl, " feet_y=", snappedf(pl.y - 0.9, 0.01), " floor=", lifts[0]["floor"], " doors_open=", snappedf(_lift_doors_cur(0, 3), 0.01))
	_lift_force(0, 1, false)
	# T10: входная дверь квартиры на петлях (закрыть/открыть)
	if apt_doors.size() > 0:
		var d0: Dictionary = apt_doors[0]
		_toggle_door(0)
		var closed_ok: bool = not bool(d0["open"])
		_toggle_door(0)
		print("TEST apt_door closed=", closed_ok, " reopened=", bool(d0["open"]), " num=", int(d0["num"]))
	# T11: NPC района (спрайты + реплика по E), подъезды/нумерация квартир (5 подъездов, 105 квартир, сквозная)
	print("TEST npcs count=", npcs.size(), " pos_tolya=", (npcs[0]["sprite"].position if npcs.size() > 0 else Vector3.ZERO))
	if npcs.size() > 0:
		_talk_to_npc(0)
		var dlg_ok: bool = _ui_mode == "dialog" and dialog_name.text.find("ТОЛЯ") >= 0
		var dlg_len: int = _dlg_lines[0].length()
		_close_dialogue()
		print("TEST npc_dialog ok=", dlg_ok, " name=", dialog_name.text, " line_len=", dlg_len)
	var nums: Array = []
	var dup := false
	for i in range(apt_doors.size()):
		var nn: int = int(apt_doors[i]["num"])
		if nn in nums:
			dup = true
		nums.append(nn)
	nums.sort()
	print("TEST apt_numbers count=", nums.size(), " unique=", not dup, " min=", (nums[0] if nums.size() > 0 else -1),
		" max=", (nums[nums.size() - 1] if nums.size() > 0 else -1), " has77=", (77 in nums), " lifts=", lifts.size())
	get_tree().quit()


func _mailboxes_count() -> int:
	var c := 0
	for it in interactives:
		if str(it["kind"]) == "mailbox":
			c += 1
	return c

func _room77_test() -> void:
	player.set_physics_process(false)
	await _wait_frames(70)
	var start := Time.get_ticks_msec()
	await _wait_frames(120)
	print("FPS77 ",120000.0/(Time.get_ticks_msec()-start))
	var prefix := "../room77/" + ("before" if "--baseline" in OS.get_cmdline_user_args() else "after")
	await _capture(prefix+"-desk.png")
	await _take(prefix+"-room.png",Vector3(-28.021,18.12,5.42),Vector3(-30.221,17.54,8.00),false)
	await _take(prefix+"-bed.png",Vector3(-30.5,18.12,6.65),Vector3(-27.6,17.0,8.4),false)
	get_tree().quit()


func _house_walk() -> void:
	await _wait_secs(.4)
	for k in ENTR_XS.size():
		var x: float = ENTR_XS[k]
		for inward in [true,false]:
			var start_z := 11.98 if inward else 7.94
			player.place_eye(Vector3(x,1.32 if inward else 1.62,start_z),Vector3(x,1.3,9.81))
			await _wait_secs(.34)
			player.fake_move = Vector2(0,-1)
			await _wait_secs(.92)
			player.fake_move = Vector2.ZERO
			await _wait_secs(.18)
			var blocked: bool = player.global_position.z > 10.09 if inward else player.global_position.z < 9.56
			print("CLOSED ",k+1," in=",inward," blocked=",blocked)
			player.place_eye(Vector3(x,1.32 if inward else 1.62,start_z),Vector3(x,1.3,9.81))
			await _wait_secs(.34)
			_prompt_target = _find_target()
			var kind := str(_prompt_target.get("kind","none"))
			if kind == "entry":
				_try_interact()
			await _wait_secs(.72)
			player.fake_move = Vector2(0,-1)
			await _wait_secs(1.52)
			player.fake_move = Vector2.ZERO
			await _wait_secs(.28)
			var z: float = player.global_position.z
			var ok := (z<9.0 if inward else z>11.4) and player.is_on_floor()
			print("PASSAGE ",k+1," in=",inward," target=",kind," z=",z," ok=",ok)
			if entry_set.doors[k].open:
				entry_set.toggle(k)
			await _wait_secs(.7)
	# Flush pending audio playback on accelerated headless runs.
	for node in find_children("*", "", true, false):
		if node is AudioStreamPlayer or node is AudioStreamPlayer3D:
			node.stop()
	var deadline := Time.get_ticks_msec()+250
	while Time.get_ticks_msec()<deadline:
		await get_tree().process_frame
	get_tree().quit()

func _house_pictures() -> void:
	player.set_physics_process(false)
	DirAccess.make_dir_recursive_absolute(SHOT_DIR+"/../house")
	var prefix := "../house/"+("before" if "--old-house" in OS.get_cmdline_user_args() else "after")
	await _wait_frames(40)
	await _take(prefix+"-front.png",Vector3(-40.57,1.36,15.45),Vector3(-41.94,1.64,10),false)
	var begin := Time.get_ticks_msec()
	await _wait_frames(180)
	print("FRONT FPS ",180000.0/(Time.get_ticks_msec()-begin))
	await _take(prefix+"-exit.png",Vector3(-41.74,1.63,5.65),Vector3(-41.94,1.43,9.8),false)
	await _take(prefix+"-hall.png",Vector3(-38.6,1.62,0),Vector3(-27.4,1.52,0),false)
	await _take(prefix+"-home.png",Vector3(-33.4,1.62,5.55),Vector3(-33.4,1,9),false)
	await _take(prefix+"-block.png",Vector3(-10,3.6,27.2),Vector3(-12,9.5,0),false)
	if entry_set:
		player.place_eye(Vector3(-41.94,1.35,14),Vector3(-41.94,1.4,10))
		entry_set.toggle(0)
		await _wait_secs(.8)
		await _take(prefix+"-open.png",Vector3(-41.94,1.35,14),Vector3(-41.94,1.4,10),false)
	get_tree().quit()

# Old GLB has a centered opening behind the shelves. Move only the two
# jambs and skirting ends. Rebuilt exports already have the correct gap.
func _align_room77() -> void:
	var room := houses.find_child("Кв_6_S_00",true,false) as MeshInstance3D
	if not room:
		return
	var original := room.mesh
	var patched := ArrayMesh.new()
	var moved := 0
	for i in original.get_surface_count():
		var arrays := original.surface_get_arrays(i)
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for j in verts.size():
			var v := verts[j]
			if v.z < 4.92 or v.z > 5.09:
				continue
			var dist := absf(v.x+29.3545)
			if absf(dist-.45)<.012 or absf(dist-.51)<.012:
				v.x += 1.2635
				verts[j] = v
				moved += 1
		arrays[Mesh.ARRAY_VERTEX] = verts
		patched.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		patched.surface_set_material(i,original.surface_get_material(i))
	if moved:
		room.mesh = patched
	print("ROOM77 jamb vertices ",moved)


func _inspect77() -> void:
	if "--door-photo" in OS.get_cmdline_user_args():
		player.set_physics_process(false)
		await _wait_frames(50)
		if not "--dusk" in OS.get_cmdline_user_args():
			await _take("../room77/exit.png",Vector3(-29.7,18.12,7.2),Vector3(-28.1,17.85,4.95),false)
			get_tree().quit()
			return
		var base := "../dusk/after-"
		await _take(base+"yard.png",Vector3(-25.62,1.38,17.45),Vector3(-20,3.15,10),false)
		await _take(base+"hall.png",Vector3(-42.2,1.62,7.52),Vector3(-40.7,1.36,2.45),false)
		await _take(base+"door.png",Vector3(-29.7,18.12,7.2),Vector3(-28.1,17.85,4.95),false)
		await _take(base+"post.png",Vector3(-42.05,1.52,4.18),Vector3(-39.54,1.35,3.65),false)
		get_tree().quit()
		return
	await _wait_secs(.35)
	for point in [Vector2(-29.96,6.48),Vector2(-28.09,6.48),Vector2(-28.09,4.52),Vector2(-37.78,4.52),Vector2(-37.78,.2)]:
		for tick in 240:
			var p: Vector3 = player.global_position
			var diff: Vector2 = point-Vector2(p.x,p.z)
			if diff.length() < .055:
				break
			player.look_at_world(Vector3(point.x,p.y+.72,point.y))
			player.fake_move = Vector2(0,-minf(1.0,diff.length()*2))
			await get_tree().physics_frame
		player.fake_move = Vector2.ZERO
		await _wait_secs(.18)
		print("WALK ",point," reached ",player.global_position," grounded=",player.is_on_floor()," flight=",player.noclip)
		for j in player.get_slide_collision_count():
			print(player.get_slide_collision(j).get_collider().get_parent().name)
	var event := InputEventKey.new()
	event.keycode = KEY_F3
	event.pressed = true
	_unhandled_input(event)
	player.look_at_world(player.global_position+Vector3(0,.72,-5))
	player.fake_move = Vector2(0,-1)
	await _wait_secs(1.1)
	player.fake_move = Vector2.ZERO
	print("FLY ",player.noclip," ",player.global_position," saved=",player.save_position())
	_unhandled_input(event)
	await _wait_secs(.3)
	print("LAND ",player.noclip," ",player.global_position," grounded=",player.is_on_floor())
	player.toggle_flight()
	player.global_position.y = 60
	player.toggle_flight()
	print("RECOVERY ",player.global_position)
	get_tree().quit()

func _district_views() -> void:
	player.set_physics_process(false)
	var path := "../district/after"
	await _wait_frames(60)
	await _take(path+"-yard.png", Vector3(-14,1.22,23),Vector3(-23,4.85,10),false)
	var start := Time.get_ticks_msec()
	await _wait_frames(160)
	print("YARD FPS ",160000.0/(Time.get_ticks_msec()-start))
	await _take(path+"-street.png",Vector3(-25.62,1.38,17.45),Vector3(-20,3.15,10),false)
	await _take(path+"-door.png",Vector3(-39.65,1.23,16.3),Vector3(-41.94,2.1,10),false)
	await _take(path+"-landing.png",Vector3(-42.2,1.62,7.52),Vector3(-40.7,1.36,2.45),false)
	await _take(path+"-stairs.png",Vector3(-38.25,1.62,.1),Vector3(-43.8,1.28,.32),false)
	await _take(path+"-shaft.png",Vector3(-43.0,1.62,3.21),Vector3(-40.5,1.26,3.65),false)
	_lift_force(0,1,true)
	await _take(path+"-car.png",Vector3(-42,1.58,3.6),Vector3(-39.3,1.18,3.65),false)
	get_tree().quit()

func _check_shafts() -> void:
	var passed := 0
	for k in 5:
		var x := float(LIFT_WALLS[k])
		for floor_no in range(1,8):
			var y := 3.3*(floor_no-1)
			_lift_force(k,floor_no,false)
			player.place_eye(Vector3(x+.68,y+1.62,LIFT_ZC+1.12),Vector3(x+.68,y+1.34,LIFT_ZC))
			await _wait_secs(.1)
			var call := str(_find_target().get("kind",""))
			player.place_eye(_lift_front_eye(k,floor_no),_lift_look_target(k,floor_no))
			player.fake_move = Vector2(0,-1)
			await _wait_secs(.47)
			var blocked: bool = player.global_position.z > LIFT_ZC+.23
			_lift_force(k,floor_no,true)
			await _wait_secs(.49)
			player.fake_move = Vector2.ZERO
			await _wait_secs(.25)
			var inside: bool = player.global_position.z < LIFT_ZC-.52 and player.is_on_floor()
			player.look_at_world(Vector3(x+.48,y+1.3,LIFT_ZC-1.48))
			var panel := str(_find_target().get("kind",""))
			player.look_at_world(_lift_front_eye(k,floor_no))
			player.fake_move = Vector2(0,-1)
			await _wait_secs(.93)
			player.fake_move = Vector2.ZERO
			await _wait_secs(.25)
			var outside: bool = player.global_position.z>LIFT_ZC+.4 and player.is_on_floor()
			if call=="lift_call" and panel=="lift_panel" and blocked and inside and outside:
				passed+=1
			else:
				print("FAIL ",k,"/",floor_no," call=",call," block=",blocked," in=",inside," panel=",panel," out=",outside," pos=",player.global_position)
	print("STOPS ",passed,"/35")
	for node in find_children("*","",true,false):
		if node is AudioStreamPlayer or node is AudioStreamPlayer3D:
			node.stop()
	var end := Time.get_ticks_msec()+650
	while Time.get_ticks_msec()<end:
		await get_tree().process_frame
	get_tree().quit(0 if passed==35 else 1)

func _core_ascent(k: int) -> void:
	var cx := float(ENTR_XS[k])
	player.place_eye(Vector3(cx-1.68,1.62,-4.04),Vector3(cx-1.68,1.62,-7))
	await _wait_secs(.24)
	for dest in [Vector3(cx-1.68,3.27,-8.07),Vector3(cx+1.68,3.27,-8.07),Vector3(cx+1.68,4.92,-4.04)]:
		player.look_at_world(dest)
		player.fake_move = Vector2(0,-1)
		await _wait_secs(1.3 if dest.y>4 or dest.x<cx else 1.08)
		player.fake_move = Vector2.ZERO
		await _wait_secs(.26)
	print("TEST stairs ",k+1," ",player.global_position," grounded=",player.is_on_floor())

func _check_stairs() -> void:
	var passed := 0
	for k in 5:
		var bx := float(CORE_X0S[k])
		for f in 6:
			for direction in [1,-1]:
				var z: float = -1.68*direction
				var floor_y := 3.3*(f if direction==1 else f+1)
				player.place_eye(Vector3(bx+2.55+z,floor_y+1.62,-4.04),Vector3(bx+2.55+z,floor_y+1.62,-7))
				await _wait_secs(.18)
				for dest in [Vector2(2.55+z,-8.05),Vector2(2.55-z,-8.05),Vector2(2.55-z,-4.04)]:
					for tick in 135:
						var p: Vector3 = player.global_position
						var gap: Vector2 = dest-Vector2(p.x-bx,p.z)
						if gap.length()<.07:
							break
						player.look_at_world(Vector3(dest.x+bx,p.y+.72,dest.y))
						player.fake_move = Vector2(0,-clampf(gap.length()*1.27,.23,1.0))
						await get_tree().physics_frame
					player.fake_move = Vector2.ZERO
					await _wait_secs(.13)
				var end_p: Vector3 = player.global_position
				if absf(end_p.y-floor_y-3.3*direction-.9)<.1 and end_p.z> -4.42 and player.is_on_floor():
					passed += 1
				else:
					print("STAIR FAIL ",k," ",f," ",direction," ",end_p)
	print("STAIRS ",passed,"/60")
	for node in find_children("*","",true,false):
		if node is AudioStreamPlayer or node is AudioStreamPlayer3D:
			node.stop()
	var deadline := Time.get_ticks_msec()+650
	while Time.get_ticks_msec()<deadline:
		await get_tree().process_frame
	get_tree().quit(0 if passed==60 else 1)

func _core_shots() -> void:
	player.set_physics_process(false)
	var path := "../dusk/bench-" if "--dusk" in OS.get_cmdline_user_args() else "../core/after-"
	await _wait_frames(55)
	await _take(path+"hall.png",Vector3(-42.2,1.62,7.52),Vector3(-40.7,1.36,2.45),false)
	await _take(path+"axis.png",Vector3(-41.94,1.6,-.42),Vector3(-41.94,1.76,-5.1),false)
	var t := Time.get_ticks_msec()
	await _wait_frames(150)
	print("CORE FPS ",150000.0/(Time.get_ticks_msec()-t))
	await _take(path+"side.png",Vector3(-40.05,4.92,-1.99),Vector3(-42.3,4.77,-5.55),false)
	await _take(path+"return.png",Vector3(-42.85,3.27,-8.57),Vector3(-40.7,3.82,-5.67),false)
	_lift_force(0,1,true)
	await _take(path+"cab.png",Vector3(-41.72,1.63,-3.21),Vector3(-41.94,1.16,-5.82),false)
	await _take(path+"floor.png",Vector3(-41.94,18.12,-3.24),Vector3(-40.2,17.54,.8),false)
	get_tree().quit()
