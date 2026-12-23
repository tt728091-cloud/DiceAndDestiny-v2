shader_type spatial;
render_mode cull_disabled;
uniform float dry = 0.0; varying vec3 T; varying vec3 tint; varying float along;
void vertex(){ T = (MODELVIEW_MATRIX * vec4(TANGENT, 0.0)).xyz; along = UV.x; float r = fract(UV.y * 47.31); tint = mix(vec3(.0060, .0062, .0056), vec3(.018, .0175, .0135), r * r); }
void fragment(){ ALBEDO = tint * mix(.6, 1.4, along); ROUGHNESS = .55; SPECULAR = .12; AO = .6; AO_LIGHT_AFFECT = .5; }
void light(){
	vec3 t = normalize(T); vec3 H = normalize(LIGHT + VIEW); float th = dot(t, H); float s = sqrt(max(0.0, 1.0 - th * th)); float tl = dot(t, LIGHT); float dl = sqrt(max(0.0, 1.0 - tl * tl)); vec3 N = dot(NORMAL, VIEW) < 0.0 ? -NORMAL : NORMAL; float wrap = clamp(dot(N, LIGHT) * .7 + .3, 0.0, 1.0);
	vec3 lc = mix(LIGHT_COLOR, vec3(dot(LIGHT_COLOR, vec3(.3, .6, .1))), .62);
	DIFFUSE_LIGHT += lc * ATTENUATION * dl * wrap * .30; SPECULAR_LIGHT += lc * ATTENUATION * wrap * wrap * (pow(s, 150.0) * .030 + pow(s, 24.0) * .0018) * SPECULAR_AMOUNT * mix(.5, 1.0, fract(along * 3.0 + tint.x * 900.0));
}
