shader_type spatial;
uniform vec3 dye : source_color;
uniform float repeat_rate;
uniform int weave;
uniform sampler2D fiber : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec2 cloth_uv;

void vertex() {
	vec3 p = VERTEX;
	vec3 n = abs(NORMAL);
	cloth_uv = n.y > .65 ? p.xz : (n.x > n.z ? p.zy : p.xy);
}

void fragment() {
	vec2 uv = cloth_uv * repeat_rate;
	vec2 d = abs(fract(uv) - .5);
	float diamond = d.x+d.y;
	float aa = clamp(fwidth(diamond),.004,.07);
	float ring = 1.0-smoothstep(.017,.017+aa,abs(diamond-.38));
	vec3 c = dye;
	if (weave == 0) {
		float petal = length(d-vec2(.135));
		float star = min(max(d.x,d.y),diamond*.72);
		float lace = 1.0-smoothstep(.03,.03+aa,abs(star-.16));
		float accent = 1.0-smoothstep(.056,.056+aa,petal);
		c *= .65+.31*smoothstep(.21,.33,diamond);
		c = mix(c,vec3(.54,.33,.17),.52*max(lace,ring));
		c = mix(c,vec3(.11,.034,.043),.8*accent);
	} else if (weave == 1) {
		c *= .83+.12*ring+.08*cos(uv.x*6.283);
	} else if (weave == 2) {
		c *= .86+.14*cos(uv.x*6.283)+.07*ring;
	} else {
		c *= .86+.14*smoothstep(.34,.37,max(d.x,d.y));
	}
	float fiber_value = texture(fiber,cloth_uv*1.3).r;
	ALBEDO = c*(.78+.33*fiber_value);
	ROUGHNESS = .93;
	SPECULAR = .18;
}
