shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;
// the outer pen line: the same model, a hair larger, seen from inside
uniform vec4 ink_col : source_color = vec4(.012,.010,.012,1.);
uniform float width = 2.2;   // pixels at 1080p
uniform float t12 = 0.0;
void vertex() {
	vec4 c = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0); vec3 n = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 h = VERTEX * 17.0; float v = .45 + .9 * (.5 + .5 * sin(h.x + sin(h.y * 1.3 + t12 * 7.0) + h.z * .8));
	vec2 d = normalize(n.xy + vec2(1e-5)) * v * width / 1080.0 * 2.0; d.x *= VIEWPORT_SIZE.y / VIEWPORT_SIZE.x; c.xy += d * c.w; POSITION = c;
}
void fragment() { ALBEDO = ink_col.rgb; }
