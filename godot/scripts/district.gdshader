shader_type spatial;
uniform sampler2D pigment : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D relief : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float metres;
uniform bool masonry;
varying vec3 pos;
varying vec3 axis;
void vertex(){
	pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	axis=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment(){
	vec3 n=normalize(axis);
	vec3 a=abs(n);
	vec3 t=a.y>.6 ? vec3(1,0,0) : (a.x>.6 ? vec3(0,0,-sign(n.x)) : vec3(sign(n.z),0,0));
	vec3 b=cross(n,t);
	vec2 uv=vec2(dot(pos,t),-dot(pos,b))/metres;
	vec4 p=texture(relief,uv);
	vec3 color=texture(pigment,uv).rgb;
	float macro=texture(relief,uv*.296+vec2(.37,.24)).b;
	float dirt=masonry ? smoothstep(.0,.62,mod(pos.y,3.3))*.14+.86 : .96;
	ALBEDO=color*dirt*(.77+.35*macro);
	ROUGHNESS=clamp(p.b,.14,.98);
	AO=p.a;
	NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*(t*(p.r-.5)+b*(p.g-.5))*1.48);
}
