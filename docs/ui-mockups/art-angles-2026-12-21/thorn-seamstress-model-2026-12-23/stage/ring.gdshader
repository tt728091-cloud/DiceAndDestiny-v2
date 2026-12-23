shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// drawn waves that run outwards: broken thin pen arcs
uniform float on = 0.0; uniform float age = 0.0; uniform float waves = 3.0; uniform float now = 0.0; uniform float col = 0.0; uniform float cut = -1.0; uniform vec3 tone : source_color = vec3(.45, .62, .52); uniform float size = 1.0; uniform float flat_ = 0.0;
float h(float n) { return fract(sin(n * 78.233) * 43758.5453); }
void vertex() { if (flat_ < .5) { vec3 c = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; POSITION = PROJECTION_MATRIX * vec4(c + vec3((UV - .5) * 2.0 * size, 0.0), 1.0); } else VERTEX = VERTEX * vec3(size * 2.0, 1.0, size * 2.0); }
void fragment() {
	vec2 p = (UV - .5) * 2.0; float r = length(p); float a = atan(p.y, p.x) / 6.2831853 + .5; float t = floor(now * 12.0); float lum = 0.0;
	for (int j = 0; j < 5; j++) { float fj = float(j); if (fj >= waves) break; float q = age - fj * .13; if (q <= 0.0 || q >= 1.0) continue; float rr = 1.0 - (1.0 - q) * (1.0 - q); rr *= .97;
		for (int k = 0; k < 3; k++) { float fk = float(k); float n = 26.0 + fk * 9.0; float seg = floor(a * n + h(fk + fj * 3.0 + t) * 3.0); float w = (.0065 - .0016 * fk) * (1.0 - q * .6); float o = rr - fk * .022 + .006 * (h(seg * 1.7 + fj + t) - .5); lum = max(lum, step(abs(r - o), w) * step(.22 + .55 * q + .12 * fk, h(seg * 2.3 + fj * 7.0 + fk * 3.0)) * (1.0 - q) * (1.0 - .2 * fk)); } }
	lum *= on; if (lum < .06) discard; lum = sqrt(lum); vec3 w = vec3(.90, .90, .86) * lum; ALBEDO = (cut >= 0.0 && SCREEN_UV.x > cut) ? w : mix(w, tone * lum * 1.4, col);
}
