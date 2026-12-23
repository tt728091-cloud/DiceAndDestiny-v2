shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, shadows_disabled, blend_mix;
// a drawn impact: white flash with black rays, three or four drawings long
uniform float age = 0.0; uniform float seed = 1.0; uniform vec3 col : source_color = vec3(.75,.03,.06); uniform vec3 pap : source_color = vec3(.95,.94,.90);
float h(float n) { return fract(sin(n * 91.345 + seed * 17.17) * 47453.545); }
void vertex() { MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]); MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(vec4(length(MODEL_MATRIX[0].xyz),0,0,0), vec4(0,length(MODEL_MATRIX[1].xyz),0,0), vec4(0,0,1,0), vec4(0,0,0,1)); }
float star(vec2 p, float n, float o, float lo, float hi) { float a = atan(p.y, p.x) / 6.28318 + .5; float x = a * n + o; float i = mod(floor(x), n); float f = abs(fract(x) - .5) * 2.0; float R = mix(lo, hi, h(i + o * 7.0)); return mix(R, lo * .55, pow(f, .55)) - length(p); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float g = .55 + .45 * smoothstep(0.0, .35, age); float hole = smoothstep(.25, 1.0, age) * .95; float r = length(p);
	float s = star(p / g, 17.0, seed, .34, .98); float s2 = star(p / g, 13.0, seed + 3.0, .16, .50); float s3 = star(p / g, 29.0, seed + 5.0, .30, 1.0);
	float aw = fwidth(s) * .8; float body = smoothstep(-aw, aw, s); float edge = smoothstep(.045 + aw, .045 - aw, s) * body; float red = smoothstep(.0, aw * 2.0, star(p / g, 17.0, seed, .34, .93)) ; float core = smoothstep(-aw, aw, s2);
	float ho = smoothstep(hole - .04, hole + .04, r + .18 * (h(floor((atan(p.y, p.x) + 3.1416) * 5.0)) - .5)); vec3 c = mix(pap, col, red * .92); c = mix(c, pap, core); c = mix(c, vec3(.01), edge); float ray = smoothstep(.0, aw, s3) * step(.35, r); c = mix(c, vec3(.01), ray * (1.0 - body)); ALBEDO = c; float late = step(.42, age); ALPHA = max(body * (1.0 - late), ray * .95 * step(late * hole * .75, r)); if (late > .5) ALBEDO = vec3(.01);
}
