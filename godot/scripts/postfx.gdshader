shader_type canvas_item;

// Пост-обработка «PS2 × MiSide»: низкое разрешение (сам вьюпорт 854x480),
// упорядоченный дизеринг, скан-линии, виньетка, лёгкая хроматическая аберрация и зерно.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform float strength : hint_range(0.0, 1.0) = 1.0;
uniform vec2 res = vec2(854.0, 480.0);
uniform float dither_levels = 22.0;
uniform float scanline = 0.10;
uniform float vignette = 0.52;
uniform float aberration = 1.0;
uniform float grain = 0.045;

float bayer2(vec2 p) {
	float x = mod(floor(p.x), 2.0);
	float y = mod(floor(p.y), 2.0);
	return mod(x * 2.0 + y * 3.0, 4.0) * 0.25;
}

float hash21(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 px = 1.0 / res;
	vec2 d = uv - vec2(0.5);
	// хроматическая аберрация усиливается к краям кадра
	vec2 off = d * dot(d, d) * aberration * px * 6.0;
	vec3 col = vec3(
		texture(screen_tex, uv + off).r,
		texture(screen_tex, uv).g,
		texture(screen_tex, uv - off).b
	);
	// упорядоченный дизеринг + лёгкая постеризация палитры
	float b = bayer2(FRAGCOORD.xy);
	vec3 q = floor(col * dither_levels + b) / dither_levels;
	col = mix(col, q, 0.55 * strength);
	// скан-линии: каждая вторая строка чуть темнее
	float sl = step(1.0, mod(FRAGCOORD.y, 2.0));
	col *= 1.0 - scanline * strength * sl;
	// виньетка
	float v = smoothstep(0.92, 0.28, length(d * vec2(1.08, 1.0)));
	col *= mix(1.0, v, vignette * strength);
	// зерно (меняется 24 раза в секунду)
	float g = hash21(floor(FRAGCOORD.xy) + floor(TIME * 24.0) * vec2(7.13, 3.71));
	col += (g - 0.5) * grain * strength;
	COLOR = vec4(clamp(col, 0.0, 1.0), 1.0);
}
