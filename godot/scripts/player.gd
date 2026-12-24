extends CharacterBody3D
# Игрок от первого лица: WASD + мышь, Shift — бег, F — фонарик (Esc/пауза — в main.gd).
# Умеет подниматься по ступеням (шаг до 0.34 м) и сообщает о шагах сигналом stepped.

signal stepped(run: bool)

const WALK_SPEED := 3.1
const RUN_SPEED := 5.2
const ACCEL := 14.0
const MOUSE_SENS := 0.0021
const GRAVITY := 18.0
const EYE_LOCAL_Y := 0.72      # камера над центром капсулы (центр капсулы = пол + 0.9)
const FEET_OFFSET := 0.9       # половина высоты капсулы
const STEP_HEIGHT := 0.34
const PITCH_LIMIT := 1.35

var yaw := 0.0
var pitch := 0.0
var mouse_sens := MOUSE_SENS    # настраиваемая чувствительность (множитель из меню паузы)
var camera: Camera3D
var flashlight: SpotLight3D
var _bob_t := 0.0
var _step_acc := 0.0
var auto_mode := false
var fake_move := Vector2.ZERO
var game: Node = null

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	auto_mode = ("--screenshot" in args) or ("--autotest" in args) or ("--bench" in args)
	var shape := CapsuleShape3D.new()
	shape.radius = 0.30
	shape.height = 1.80
	var cs := CollisionShape3D.new()
	cs.shape = shape
	add_child(cs)

	camera = Camera3D.new()
	camera.position = Vector3(0.0, EYE_LOCAL_Y, 0.0)
	camera.fov = 72.0
	camera.near = 0.04
	camera.far = 260.0
	# мягкое дальнее размытие (эффект глубины резкости «как в кино»)
	var cam_attr := CameraAttributesPractical.new()
	cam_attr.dof_blur_far_enabled = true
	cam_attr.dof_blur_far_distance = 36.0
	cam_attr.dof_blur_far_transition = 18.0
	cam_attr.dof_blur_amount = 0.055
	camera.attributes = cam_attr
	add_child(camera)

	flashlight = SpotLight3D.new()
	flashlight.position = Vector3(0.22, -0.18, 0.06)
	flashlight.light_color = Color(1.0, 0.93, 0.80)
	flashlight.light_energy = 5.0
	flashlight.light_specular = 0.6
	flashlight.light_volumetric_fog_energy = 2.6
	flashlight.spot_range = 26.0
	flashlight.spot_angle = 28.0
	flashlight.spot_angle_attenuation = 0.85
	flashlight.spot_attenuation = 0.7
	flashlight.shadow_enabled = true
	flashlight.shadow_bias = 0.06
	flashlight.shadow_normal_bias = 1.4
	camera.add_child(flashlight)

	floor_max_angle = deg_to_rad(48.0)
	floor_snap_length = 0.28
	safe_margin = 0.02
	if not auto_mode:
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)

func place_eye(eye_world: Vector3, target_world: Vector3) -> void:
	"""Поставить игрока так, чтобы камера была в eye_world и смотрела на target_world."""
	global_position = eye_world - Vector3(0.0, EYE_LOCAL_Y, 0.0)
	velocity = Vector3.ZERO
	look_at_world(target_world)

func look_at_world(target_world: Vector3) -> void:
	var eye := global_position + Vector3(0.0, EYE_LOCAL_Y, 0.0)
	var dir := target_world - eye
	if dir.length() < 0.001:
		return
	var h := Vector2(dir.x, dir.z).length()
	yaw = atan2(-dir.x, -dir.z)
	pitch = clamp(atan2(dir.y, max(h, 0.001)), -PITCH_LIMIT, PITCH_LIMIT)
	rotation.y = yaw
	if camera:
		camera.rotation.x = pitch

func _ui_blocked() -> bool:
	return game != null and bool(game.get("ui_open"))

func _unhandled_input(event: InputEvent) -> void:
	if auto_mode or _ui_blocked():
		return
	if event is InputEventMouseMotion and Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
		var mm := event as InputEventMouseMotion
		yaw -= mm.relative.x * mouse_sens
		pitch -= mm.relative.y * mouse_sens
		pitch = clamp(pitch, -PITCH_LIMIT, PITCH_LIMIT)
		rotation.y = yaw
		camera.rotation.x = pitch
	elif event is InputEventKey and event.pressed and not event.echo:
		var key := (event as InputEventKey).keycode
		if key == KEY_F:
			flashlight.visible = not flashlight.visible
	elif event is InputEventMouseButton and event.pressed:
		if (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT and Input.get_mouse_mode() != Input.MOUSE_MODE_CAPTURED:
			Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)

func _try_step_up(delta: float) -> void:
	# Подъём на низкую ступеньку (крыльцо): если впереди препятствие, пробуем приподняться и шагнуть вперёд.
	if not is_on_floor():
		return
	var horiz := Vector3(velocity.x, 0.0, velocity.z) * delta
	if horiz.length() < 0.0008:
		return
	var from := global_transform
	var up := Vector3.UP * STEP_HEIGHT
	if test_move(from, up):
		return
	var raised := from.translated(up)
	if test_move(raised, horiz):
		return
	var hdir := horiz.normalized()
	# Спуск ищем с нескольких точек впереди: если капсула едва зашла за край ступени/порога,
	# луч из первой точки цепляет угол (наклонная нормаль) и даёт неверную высоту подъёма.
	for extra in [0.0, 0.10, 0.20, 0.28, 0.36, 0.46]:
		var adv: Vector3 = horiz + hdir * float(extra)
		if extra > 0.0 and test_move(raised, adv):
			break
		var fwd := raised.translated(adv)
		var col := KinematicCollision3D.new()
		if not test_move(fwd, Vector3.DOWN * (STEP_HEIGHT + 0.04), col):
			continue
		if col.get_normal().y < 0.88:
			continue          # зацепили угол ступени — пробуем чуть дальше
		var travel := col.get_travel().length()
		var rise := STEP_HEIGHT - travel
		if rise > 0.015 and rise <= STEP_HEIGHT:
			global_position.y += rise
		return

var noclip := false
var flight_origin := Vector3.ZERO

func toggle_flight() -> void:
	velocity = Vector3.ZERO
	if not noclip:
		flight_origin = global_position
		noclip = true
		camera.position = Vector3.UP * EYE_LOCAL_Y
		game._show_toast("Полёт · WASD · Пробел / Ctrl · Shift быстрее · F3 выход")
		return
	var hit := KinematicCollision3D.new()
	var landing := global_transform.translated(Vector3.UP*.055)
	var safe := test_move(landing, Vector3.DOWN*2.6, hit, .002, true)
	if safe and hit.get_normal().y > .78:
		landing.origin += hit.get_travel() + Vector3.UP*.012
		var query := PhysicsShapeQueryParameters3D.new()
		query.shape = (get_child(0) as CollisionShape3D).shape
		query.transform = landing
		query.exclude = [get_rid()]
		safe = get_world_3d().direct_space_state.intersect_shape(query,1).is_empty()
	else:
		safe = false
	global_position = landing.origin if safe else flight_origin
	noclip = false
	game._show_toast("Ходьба" if safe else "Нет места для посадки · возврат к началу полёта")

func save_position() -> Array:
	var p := flight_origin if noclip else global_position
	return [p.x,p.y,p.z]


func _physics_process(delta: float) -> void:
	if _ui_blocked():
		velocity = Vector3.ZERO
		return
	var iv := fake_move
	if Input.is_key_pressed(KEY_W):
		iv.y -= 1.0
	if Input.is_key_pressed(KEY_S):
		iv.y += 1.0
	if Input.is_key_pressed(KEY_A):
		iv.x -= 1.0
	if Input.is_key_pressed(KEY_D):
		iv.x += 1.0
	if iv.length() > 1.0:
		iv = iv.normalized()
	if noclip:
		var vertical := float(Input.is_key_pressed(KEY_SPACE))-float(Input.is_key_pressed(KEY_CTRL))
		var motion := camera.global_basis * Vector3(iv.x,0,iv.y) + Vector3.UP*vertical
		var rate := 12.0 if Input.is_key_pressed(KEY_SHIFT) else (1.0 if Input.is_key_pressed(KEY_ALT) else 4.0)
		global_position += motion.limit_length(1.0)*rate*delta
		return
	var speed := RUN_SPEED if Input.is_key_pressed(KEY_SHIFT) else WALK_SPEED
	var dir := transform.basis * Vector3(iv.x, 0.0, iv.y)
	dir.y = 0.0
	if dir.length() > 0.001:
		dir = dir.normalized()
	var target := dir * speed
	velocity.x = move_toward(velocity.x, target.x, ACCEL * delta)
	velocity.z = move_toward(velocity.z, target.z, ACCEL * delta)
	if is_on_floor():
		velocity.y = 0.0
	else:
		velocity.y -= GRAVITY * delta
	_try_step_up(delta)
	move_and_slide()
	# шаги
	var hspd := Vector2(velocity.x, velocity.z).length()
	if is_on_floor() and hspd > 0.6:
		_step_acc += delta * hspd
		if _step_acc >= 1.55:
			_step_acc = 0.0
			stepped.emit(hspd > 4.0)
	else:
		_step_acc = min(_step_acc, 1.0)
	# лёгкое покачивание головы при ходьбе
	if is_on_floor() and hspd > 0.4:
		_bob_t += delta * (4.6 + hspd * 0.9)
		camera.position = Vector3(cos(_bob_t * 0.5) * 0.012, EYE_LOCAL_Y + abs(sin(_bob_t)) * 0.022, 0.0)
	else:
		camera.position = camera.position.lerp(Vector3(0.0, EYE_LOCAL_Y, 0.0), clamp(delta * 8.0, 0.0, 1.0))
