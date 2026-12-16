extends Node2D
# lab.gd - the night-time wizard lab.
# Layers, back to front:
#   1. space behind the window  (drawn here, in _draw)
#   2. room.png                 (the painting, window cut out)
#   3. effects                  (light, flicker, sparks, bubbles - added on top)
# Every movement repeats a whole number of times per loop, so the video loops cleanly.

const LOOP_SECONDS := 20.0
const FPS := 30
const SIZE := Vector2(1920, 1080)

# Where things are in room.png (pixels from the top-left corner)
const WINDOW_CENTER := Vector2(1447, 266)
const WINDOW_RADIUS := 250.0
const CANDLE := Vector2(171, 338)
const WALL_CANDLES := [Vector2(756, 308), Vector2(796, 302), Vector2(840, 322)]
# laptop screen corners: top-left, top-right, bottom-right, bottom-left
const SCREEN := [Vector2(575, 540), Vector2(817, 553), Vector2(855, 763), Vector2(603, 771)]
const FLASK_ROUND := Vector2(984, 700)
const FLASK_CONE := Vector2(1104, 770)
const FLASK_SMALL := Vector2(1193, 775)
const COIL_SPHERE := Vector2(1793, 387)
const COIL_BASE := Vector2(1807, 850)
const CRYSTAL := Vector2(236, 392)

var frame := 0
var stars := []      # each star: [position, size, brightness]
var motes := []      # floating dust: [start position, size, speed]
var glow: GradientTexture2D
var effects: Node2D
var screen_cover: Node2D
var space_tex: Texture2D
var sigil_tex: Texture2D


func _ready():
	# A soft round "light blob" texture, white in the middle, fading to nothing.
	var gradient := Gradient.new()
	gradient.set_color(0, Color(1, 1, 1, 1))
	gradient.set_color(1, Color(1, 1, 1, 0))
	glow = GradientTexture2D.new()
	glow.gradient = gradient
	glow.fill = GradientTexture2D.FILL_RADIAL
	glow.fill_from = Vector2(0.5, 0.5)
	glow.fill_to = Vector2(1.0, 0.5)
	glow.width = 256
	glow.height = 256

	var rng := RandomNumberGenerator.new()
	rng.seed = 42
	for i in 140:
		var pos := Vector2(rng.randf_range(-WINDOW_RADIUS, WINDOW_RADIUS), rng.randf_range(-WINDOW_RADIUS, WINDOW_RADIUS))
		stars.append([pos, rng.randf_range(0.5, 1.6), rng.randf_range(0.3, 0.9)])
	for i in 45:
		var start := Vector2(rng.randf_range(80, 1250), rng.randf_range(250, 900))
		motes.append([start, rng.randf_range(1.0, 2.5), rng.randi_range(1, 2)])

	space_tex = load("res://space.png")
	sigil_tex = load("res://sigil.png")

	# Layer 2: the painting
	var room := Sprite2D.new()
	room.texture = load("res://room.png")
	room.centered = false
	add_child(room)

	# Layer 2b: dark glass over the painted laptop screen, so our own sigil can replace it
	screen_cover = Node2D.new()
	add_child(screen_cover)
	screen_cover.draw.connect(_draw_screen_cover)

	# Layer 3: effects, blended as light ("add" makes colours brighten what is under them)
	effects = Node2D.new()
	var light_blend := CanvasItemMaterial.new()
	light_blend.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	effects.material = light_blend
	add_child(effects)
	effects.draw.connect(_draw_effects)


func _process(_delta):
	frame += 1
	queue_redraw()
	screen_cover.queue_redraw()
	effects.queue_redraw()
	if OS.has_feature("movie") and frame >= LOOP_SECONDS * FPS:
		get_tree().quit()


func phase() -> float:
	return fmod(frame / float(FPS), LOOP_SECONDS) / LOOP_SECONDS


func wave(times: int) -> float:
	return sin(TAU * phase() * times)


# Draw the soft light texture as a glowing blob.
func blob(on: CanvasItem, center: Vector2, radius: float, color: Color):
	on.draw_texture_rect(glow, Rect2(center - Vector2(radius, radius), Vector2(radius, radius) * 2), false, color)


# ---------- Layer 1: space ----------
func _draw():
	var p := phase()
	draw_rect(Rect2(Vector2.ZERO, SIZE), Color(0.01, 0.01, 0.04))

	# the space photo, drifting in a slow circle and gently zooming
	var drift := Vector2(sin(TAU * p), cos(TAU * p)) * 30
	var size := WINDOW_RADIUS * 3.4 * (1.0 + 0.03 * wave(1))
	draw_texture_rect(space_tex, Rect2(WINDOW_CENTER + drift - Vector2(size, size) / 2, Vector2(size, size)), false, Color(0.85, 0.85, 0.95))

	# stars drift across once per loop and twinkle
	var span := 2.0 * WINDOW_RADIUS
	for s in stars:
		var x: float = fposmod(s[0].x + WINDOW_RADIUS + p * span, span) - WINDOW_RADIUS
		var twinkle: float = s[2] * (0.7 + 0.3 * sin(TAU * p * 4 + s[1] * 13.0))
		draw_circle(WINDOW_CENTER + Vector2(x, s[0].y), s[1], Color(0.9, 0.93, 1.0, twinkle))

	# a shooting star once per loop
	var meteor := fposmod(p * 1.0 - 0.3, 1.0)
	if meteor < 0.06:
		var k := meteor / 0.06
		var head := WINDOW_CENTER + Vector2(-180, -150) + Vector2(330, 210) * k
		draw_line(head, head - Vector2(90, 57), Color(1, 1, 1, 0.5 * (1 - k)), 2.0)


# ---------- Layer 2b: cover the painted screen ----------
func _draw_screen_cover():
	screen_cover.draw_colored_polygon(PackedVector2Array(SCREEN), Color(0.01, 0.025, 0.06))


# A 0..1 square, centred on the laptop screen and turned to match its top edge,
# kept square so the sigil stays round.
func screen_transform() -> Transform2D:
	var across: Vector2 = SCREEN[1] - SCREEN[0]
	var down: Vector2 = SCREEN[3] - SCREEN[0]
	var side := minf(across.length(), down.length())
	var x_axis := across.normalized() * side
	var y_axis := x_axis.orthogonal() * -1.0    # straight "down" from the top edge, same length
	var center: Vector2 = (SCREEN[0] + SCREEN[1] + SCREEN[2] + SCREEN[3]) / 4
	return Transform2D(x_axis, y_axis, center - (x_axis + y_axis) / 2)


# ---------- Layer 3: light effects ----------
func _draw_effects():
	var p := phase()

	# main candle: warm light that flickers and spills over the desk
	var flicker := 1.0 + 0.10 * wave(7) + 0.06 * wave(19) + 0.03 * wave(43)
	blob(effects, CANDLE + Vector2(0, 120), 520 * flicker, Color(1.0, 0.55, 0.2, 0.10))
	blob(effects, CANDLE, 150 * flicker, Color(1.0, 0.6, 0.25, 0.35))
	blob(effects, CANDLE, 40 * flicker, Color(1.0, 0.8, 0.5, 0.45))

	# wall candles: small, each flickering on its own rhythm
	var rhythm := [11, 13, 17]
	for i in WALL_CANDLES.size():
		var f := 1.0 + 0.15 * wave(rhythm[i]) + 0.05 * wave(rhythm[i] * 3)
		blob(effects, WALL_CANDLES[i], 55 * f, Color(1.0, 0.6, 0.25, 0.30))

	# purple crystal / potion jar on the shelf: slow magical pulse
	blob(effects, CRYSTAL, 110, Color(0.6, 0.2, 1.0, 0.16 + 0.10 * wave(2)))

	# laptop screen: the spinning sigil, tilted to match the screen
	var screen_pulse := 0.5 + 0.5 * wave(2)
	var center: Vector2 = (SCREEN[0] + SCREEN[1] + SCREEN[2] + SCREEN[3]) / 4
	effects.draw_set_transform_matrix(screen_transform() * Transform2D(TAU * p, Vector2(0.5, 0.5)))
	effects.draw_texture_rect(sigil_tex, Rect2(-0.46, -0.46, 0.92, 0.92), false, Color(1, 1, 1, 0.35))
	effects.draw_texture_rect(sigil_tex, Rect2(-0.42, -0.42, 0.84, 0.84), false, Color(0.8, 0.95, 1.0, 0.7 + 0.25 * screen_pulse))
	effects.draw_set_transform_matrix(screen_transform() * Transform2D(-TAU * p * 2, Vector2(0.5, 0.5)))
	effects.draw_texture_rect(sigil_tex, Rect2(-0.2, -0.2, 0.4, 0.4), false, Color(1, 1, 1, 0.25))
	effects.draw_set_transform_matrix(Transform2D.IDENTITY)
	blob(effects, center + Vector2(0, 60), 300, Color(0.15, 0.4, 1.0, 0.10 + 0.05 * screen_pulse))

	# potion flasks: green glow that breathes
	var potion := 0.5 + 0.5 * wave(3)
	blob(effects, FLASK_ROUND, 140, Color(0.2, 1.0, 0.3, 0.18 + 0.10 * potion))
	blob(effects, FLASK_CONE, 110, Color(0.2, 1.0, 0.3, 0.14 + 0.08 * potion))
	blob(effects, FLASK_SMALL, 80, Color(0.2, 1.0, 0.3, 0.12 + 0.08 * potion))

	# bubbles rising inside the round flask and the cone
	for i in 7:
		var rise := fposmod(p * 4 + i / 7.0, 1.0)
		var bx := FLASK_ROUND.x - 30 + i * 10 + sin(TAU * (rise + i * 0.3)) * 3
		effects.draw_circle(Vector2(bx, FLASK_ROUND.y + 35 - rise * 70), 2.5, Color(0.6, 1.0, 0.7, 0.6 * (1 - rise)))
	for i in 4:
		var rise := fposmod(p * 5 + i / 4.0, 1.0)
		effects.draw_circle(Vector2(FLASK_CONE.x - 12 + i * 8, FLASK_CONE.y + 20 - rise * 45), 2.0, Color(0.6, 1.0, 0.7, 0.5 * (1 - rise)))

	# floating dust, rising slowly, catching the light
	for m in motes:
		var travel: float = fposmod(m[0].y - p * 300 * m[2], 650.0) + 250
		var mx: float = m[0].x + sin(TAU * (p * m[2] + m[0].x * 0.01)) * 12
		effects.draw_circle(Vector2(mx, travel), m[1], Color(1.0, 0.8, 0.6, 0.10))

	# tesla coil: steady blue aura, plus bursts of lightning
	var hum := 0.5 + 0.5 * wave(5)
	blob(effects, COIL_SPHERE, 220, Color(0.2, 0.5, 1.0, 0.18 + 0.08 * hum))
	blob(effects, COIL_BASE, 150, Color(0.2, 0.5, 1.0, 0.12 + 0.06 * hum))

	var tick := frame % int(LOOP_SECONDS * FPS)
	if tick % 40 < 5:
		var rng := RandomNumberGenerator.new()
		rng.seed = tick
		blob(effects, COIL_SPHERE, 320, Color(0.4, 0.7, 1.0, 0.25))
		for bolt in 4:
			# each bolt leaves the sphere at a random angle and zig-zags outward
			var angle := rng.randf_range(-PI, PI)
			var dir := Vector2.from_angle(angle)
			var point := COIL_SPHERE + dir * 100
			var points := PackedVector2Array([point])
			for step in 6:
				var side_step := dir.orthogonal() * rng.randf_range(-14, 14)
				point += dir * rng.randf_range(10, 20) + side_step
				points.append(point)
			effects.draw_polyline(points, Color(0.3, 0.6, 1.0, 0.30), 6.0)
			effects.draw_polyline(points, Color(0.85, 0.95, 1.0, 0.9), 1.5)
