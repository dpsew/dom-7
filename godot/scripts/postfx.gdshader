shader_type canvas_item;

// Современный кинематографичный пост-фильтр («чистая» картинка 720p в духе MiSide):
// мягкая виньетка, тонкая хроматическая аберрация по краям, плёночное зерно, лёгкий цветовой грейд
// (тёплые света / холодные тени, чуть приподнятая насыщенность и контраст). Тяжёлый PS2-дизеринг убран.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform vec2 res = vec2(1280.0, 720.0);
uniform float vignette = 0.36;
uniform float aberration = 0.55;
uniform float grain = 0.028;
uniform float saturation = 1.10;
uniform float contrast = 1.07;

float hash21(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 d = uv - vec2(0.5);
	vec2 px = 1.0 / res;
	// хроматическая аберрация: тонкая, растёт к краям кадра
	vec2 off = d * dot(d, d) * aberration * px * 5.0;
	vec3 col = vec3(
		texture(screen_tex, uv + off).r,
		texture(screen_tex, uv).g,
		texture(screen_tex, uv - off).b
	);
	// грейд: контраст S-кривой + насыщенность
	float l = dot(col, vec3(0.2126, 0.7152, 0.0722));
	col = mix(vec3(l), col, saturation);
	col = clamp((col - 0.5) * contrast + 0.5, 0.0, 4.0);
	// тёплые света / холодные тени (мягкое разделение тонов)
	float hi = smoothstep(0.45, 0.95, l);
	col *= mix(vec3(0.96, 0.99, 1.06), vec3(1.05, 1.015, 0.96), hi);
	// мягкая виньетка
	float v = smoothstep(0.95, 0.32, length(d * vec2(1.06, 1.0)));
	col *= mix(1.0, v, vignette);
	// плёночное зерно (плавное, не пиксельное)
	float g = hash21(floor(uv * res) + floor(TIME * 24.0) * vec2(7.13, 3.71));
	col += (g - 0.5) * grain;
	COLOR = vec4(clamp(col, 0.0, 1.0), 1.0);
}
