shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// the drawn rays round the eye
uniform float on = 0.0; uniform float now = 0.0; uniform float col = 0.0; uniform float cut = -1.0; uniform float size = .42; uniform vec3 tone_a = vec3(.050, .36, .165); uniform vec3 tone_b = vec3(.52, .92, .66);
float h(float n) { return fract(sin(n * 78.233) * 43758.5453); }
void vertex() { vec3 c = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; c.z += .06; POSITION = PROJECTION_MATRIX * vec4(c + vec3((UV - .5) * 2.0 * size, 0.0), 1.0); }
void fragment() {
	vec2 p = (UV - .5) * 2.0; p.x *= 1.12; float r = length(p); float a = atan(p.y, p.x) / 6.2831853 + .5; float t = floor(now * 12.0); float lum = 0.0; float core = .088 * on;
	for (int j = 0; j < 2; j++) { // two rings of thin strokes that come to a point
		float n = j == 0 ? 34.0 : 57.0; float k = floor(a * n); float q = h(k * 1.7 + t * 17.0 + float(j) * 5.0); float l = core + (.10 + .52 * q * q * h(k * 2.7 + 5.0)) * on * (j == 0 ? 1.0 : .6); float u = clamp((r - core * .8) / max(l - core * .8, .001), 0.0, 1.0);
		float half_ = mix(.030, .0, u) * (.35 + .8 * h(k + 3.0)) * (.4 + r); float d = abs(fract(a * n) - .5) / n * 6.2831853 * r; lum = max(lum, step(d, half_ * .55) * step(u, .999) * step(.30, h(k * 1.9 + t)) * (1.0 - .35 * u)); }
	float rag = core * (.92 + .16 * h(floor(a * 40.0) + t)); if (r < rag) lum = 1.0 - .35 * step(.8, h(floor(a * 60.0) * 3.0 + t)) * smoothstep(rag * .45, rag, r); if (lum < .12) discard;
	vec3 wh = vec3(.90, .90, .86) * lum; vec3 g = mix(tone_a, tone_b, smoothstep(core * 1.5, core * .5, r)) * lum; ALBEDO = (cut >= 0.0 && SCREEN_UV.x > cut) ? wh : mix(wh, g, col);
}
