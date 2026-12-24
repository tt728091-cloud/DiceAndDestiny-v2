shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// a drop a blade throws off: dark, thin behind, with a pale pen edge so that it stands out from dark stone (../ink_harm.gd)
uniform float col = 0.0;
varying flat float luck;
void vertex() { luck = INSTANCE_CUSTOM.x; }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float w = mix(.18, 1.0, smoothstep(-1.0, .55, p.x)) * sqrt(max(1.0 - pow(max(p.x, 0.0), 4.0), 0.0)); float e = abs(p.y) / max(w, .01);
	vec3 blood = mix(vec3(.012), mix(vec3(.10, .007, .004), vec3(.19, .014, .008), luck), col); float edge = smoothstep(.45, .85, e) * step(p.y, 0.0);
	ALBEDO = blood + mix(vec3(.30), vec3(.26, .10, .075), col) * edge; ALPHA = smoothstep(1.0, .8, e);
}
