shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix;
// one flying drop of water: a teardrop along its own flight, dark in the middle, bright at the rim and head, like a lens
uniform vec3 rim : source_color = vec3(.40, .50, .47); uniform float bright = 1.0; uniform float stretch = 1.0;
varying float fade;
void vertex(){
	vec3 up = normalize(MODEL_MATRIX[1].xyz); float sc = length(MODEL_MATRIX[1].xyz); vec3 pos = MODEL_MATRIX[3].xyz; vec3 look = normalize(CAMERA_POSITION_WORLD - pos); vec3 right = cross(up, look); float k = length(right); right /= max(k, .001); vec3 u2 = cross(look, right); u2 = mix(right, u2, 1.0); float l = mix(.35, 1.0, k) * stretch;
	vec3 w = pos + right * VERTEX.x * sc + u2 * VERTEX.y * sc * l; VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz; fade = COLOR.a;
}
void fragment(){
	vec2 p = UV * 2.0 - 1.0; float w = mix(.95, .10, smoothstep(-.55, 1.0, p.y)); float d = length(vec2(p.x / w, p.y < -.35 ? (p.y + .35) / .6 : 0.0)); float body = smoothstep(1.0, .72, d) * smoothstep(1.0, .75, abs(p.y)); float edge = smoothstep(.35, .95, d); float glint = smoothstep(.34, .05, length(vec2(p.x + .28, (p.y + .45) * .8)));
	ALBEDO = (rim * (.10 + .55 * edge) + vec3(.9, 1.0, .96) * glint * 1.3) * bright; ALPHA = body * (.16 + .36 * edge + glint * .8) * fade * .75;
}
