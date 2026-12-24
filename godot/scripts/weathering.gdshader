shader_type spatial;
uniform sampler2D surface_noise: repeat_enable, filter_linear_mipmap;
uniform bool stone;
varying vec3 p;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;}
void fragment(){
	vec2 uv=vec2(p.x+p.z,p.y);
	float grain=texture(surface_noise,uv*vec2(.34,.39)).r;
	float stripe=texture(surface_noise,uv*vec2(.097,1.82)).r;
	float macro=texture(surface_noise,uv*.09).r;
	if(stone){
		float wet=1.0-smoothstep(-.38,.28,p.y+.74*(macro-.6)+.16*(grain-.5));
		ALBEDO=mix(vec3(.065,.071,.082),vec3(.235,.213,.193),smoothstep(.42,.83,grain*.63+macro*.37))*(1.-.54*wet);
		ROUGHNESS=.89-.48*wet;
	}else{
		float white=smoothstep(.29,.61,macro+.037*p.y-.16);
		float fleck=smoothstep(.55,.73,stripe*.84+grain*.16);
		ALBEDO=mix(vec3(.029,.018,.013),vec3(.49,.43,.36),white*fleck);
		ROUGHNESS=.91;
	}
}
