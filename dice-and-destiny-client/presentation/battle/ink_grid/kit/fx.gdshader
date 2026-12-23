shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// drawn effects: white pen strokes that are redrawn twelve times a second. kind 0 missile, 1 ball of fire, 2 burst of strokes, 3 sword arc, 4 ring on the ground, 5 scorched ground, 6 flames standing on the ground
uniform int kind = 0; uniform float age = 0.0; uniform float seed = 0.0; uniform float now = 0.0; uniform float col = 0.0; uniform float power = 1.0; uniform float dense = 1.0; uniform sampler2D fire : filter_linear_mipmap, repeat_disable; uniform float lod = 0.0;   // the sheet of drawn flames: b/fire
uniform vec3 tone_a : source_color = vec3(.60, .24, .09); uniform vec3 tone_b : source_color = vec3(.95, .74, .42);   // colour of the thin strokes, colour of the bright heart

float h(float n) { return fract(sin(n * 78.233 + seed * 3.17) * 43758.5453); }
float n1(float x) { float i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(h(i), h(i + 1.0), f); }
float sheet(vec2 uv) { return smoothstep(.16, .62, textureLod(fire, uv, lod).r); }
void fragment() {
	float t = floor(now * 12.0); vec2 p = (UV - .5) * 2.0; float r = length(p); float an = atan(p.y, p.x) / TAU + .5; float lum = 0.0; float heat = 0.0; float a = 1.0;
	if (kind == 0) { // a spear of light: x runs from tail to head
		float x = UV.x; float y = p.y + .16 * (n1(x * 5.0 + t) - .5) * (1.0 - x); float hw = x > .86 ? (1.0 - x) / .14 : pow(x / .86, 1.6); float e = abs(y) / max(hw * .42, .001); float k = floor((y + 1.0) * 14.0); float ln = step(abs(fract((y + 1.0) * 14.0) - .5), .26) * step(.45 - .3 * x, h(k + floor(x * 5.0 - now * 14.0)));
		lum = e < .45 ? 1.0 : (e < 1.0 ? .85 * ln : .6 * ln * step(abs(y), hw * .95) * step(.55, h(k * 3.0 + t))); heat = 1.0 - e * .6; }
	else if (kind == 1) { // the drawn ball of fire: its tongues lash about, and every few frames it is turned over
		float tk = floor(now * 12.0 / 2.0); vec2 q = p; q.x *= h(tk) > .5 ? 1.0 : -1.0; float tw = .16 * (h(tk + 3.0) - .5) + .10 * sin(r * 7.0 - t * 1.4) * r; q = mat2(vec2(cos(tw), sin(tw)), vec2(-sin(tw), cos(tw))) * q; q *= 1.0 + .10 * (n1(an * 9.0 + tk * 1.7) - .5) * smoothstep(0.0, .1, an) * smoothstep(1.0, .9, an);
		lum = max(abs(q.x), abs(q.y)) > .98 ? 0.0 : sheet(vec2(1.0 / 1.5 * 1.0 + (q.x * .5 + .5) / 3.0, q.y * .5 + .5)); if (r > .2) lum = max(lum, .16 * smoothstep(.62, .3, r)); heat = 1.05 - r * 1.25; }
	else if (kind == 2) { // strokes flying out from a hit
		float n = 38.0 * dense; float k = floor(an * n); float q = h(k * 1.7); float o = pow(age, .55); float from = o * (.18 + .55 * q); float to = from + (.12 + .40 * h(k + 9.0)) * (1.0 - age * .8); float w = mix(.36, .04, clamp((r - from) / max(to - from, .01), 0.0, 1.0)) * (.35 + .75 * h(k + 3.0));
		lum = step(from, r) * step(r, to) * step(abs(fract(an * n) - .5), w) * step(.28, h(k * 2.3)); float c = .24 * (1.0 - smoothstep(.0, .45, age)); if (r < c * (.8 + .3 * h(floor(an * 22.0) + t))) lum = 1.0; heat = 1.0 - r; a = 1.0 - smoothstep(.65, 1.0, age); }
	else if (kind == 3) { // the way the blade went: a crescent of long strokes, first drawn, then wiped away from its start
		float th = fract(an + .25); float s = th / .62; if (s > 1.0) discard; float head = smoothstep(.0, .42, age) * 1.05; float tail = smoothstep(.30, 1.0, age) * 1.1; if (s > head || s < tail) discard; float u = clamp((s - tail) / max(head - tail, .01), 0.0, 1.0); float wd = .30 * sin(PI * clamp(s * .92 + .06, 0.0, 1.0)) * (.35 + .65 * u); float d = (.93 - r) / max(wd, .001); if (d < 0.0 || d > 1.0) discard;
		float k = floor((.93 - r) * 62.0); float ln = step(abs(fract((.93 - r) * 62.0) - .5), .30); lum = d < .22 ? 1.0 : ln * step(d * .85 + .25 * (1.0 - u), h(k + floor(s * 7.0 + h(k) * 4.0)) + .35) * (1.0 - .45 * d); heat = 1.0 - d; }
	else if (kind == 4) { float o = .15 + .80 * pow(age, .6); float wob = .035 * (n1(an * 9.0 + t) - .5) * smoothstep(0.0, .1, an) * smoothstep(1.0, .9, an); float k = floor(an * 150.0 * dense); float w = (.007 + .013 * n1(an * 60.0 * dense + floor(t * .5))) / dense; lum = smoothstep(w * 1.2, w * .6, abs(r + wob - o)) * step(.15 + .6 * age, n1(an * 40.0 + t)); lum = max(lum, .8 * smoothstep(.014 / dense, .005 / dense, abs(r - wob - o * .74)) * step(.45 + .45 * age, n1(an * 26.0 + 7.0 + t))); a = 1.0 - age; heat = .4; }
	else if (kind == 5) { float f = n1(an * 12.0) * .6 + n1(an * 37.0) * .4; f = mix(f, n1(0.0) * .6 + n1(100.0) * .0, 0.0); float rim = .62 + .34 * f; float k = floor(an * 90.0); float ln = step(abs(fract(an * 90.0) - .5), .22 + .2 * h(k)); float s = smoothstep(rim, rim * .35, r); lum = 0.0; a = clamp(s * .9 + ln * step(r, rim * 1.12) * step(.4, h(k)) * .5, 0.0, 1.0) * power; float ember = step(.975, h(floor(p.x * 34.0) + floor(p.y * 34.0) * 57.0)) * step(r, rim) * (.5 + .5 * sin(now * 5.0 + h(floor(p.x * 34.0)) * 9.0)) * (1.0 - age); lum = ember; heat = .7; }
	else { // flames on the ground: one of the two drawn camp-fire shapes behind, two or three of the drawn tongues in front, each licking on its own beat
		float y = 1.0 - UV.y;
		for (int i = 0; i < 4; i++) { float k = float(i); if (i > 0 && h(k * 7.7) < .22) continue; float beat = floor((now * 12.0 + h(k + 21.0) * 3.0) / 3.0); float c = h(k * 1.9 + beat * .77); float up = (i == 0 ? .74 : .52 + .44 * h(k * 3.1)) * (.86 + .22 * h(k * 2.3 + beat)) * power; float v = y / max(up, .02); if (v > 1.0) continue;
			float sway = (.10 * (h(k + 8.0 + beat * 1.3) - .5) + .030 * sin(v * 8.0 - t * 1.2 + k * 2.0)) * v * 2.0; float cx = i == 0 ? 0.0 : (k - 2.0) * .42 + (h(k * 1.9 + 2.0) - .5) * .22; float hw = i == 0 ? .78 : .30; float d = (p.x - cx - sway) / hw; if (abs(d) > .97) continue; if (h(k * 5.0 + beat * 2.1) > .5) d = -d;
			float u0 = i == 0 ? (4.0 + 2.0 * floor(c * 2.0)) / 12.0 : floor(c * 4.0) / 12.0; float u1 = i == 0 ? 2.0 / 12.0 : 1.0 / 12.0; float q = sheet(vec2(u0 + (d * .5 + .5) * u1, 1.0 - v)); if (q > lum) { lum = q; heat = 1.0 - v * 1.15; } }
		lum *= smoothstep(0.0, .03, y); }
	if (lum < .08 && kind != 5) discard;
	vec3 w = vec3(.92, .91, .86) * pow(lum, 1.4); vec3 g = mix(tone_a, tone_b, clamp(heat, 0.0, 1.0)) * pow(lum, 1.1); ALBEDO = kind == 5 ? mix(vec3(.006), mix(w, g, col), step(.05, lum)) : mix(w, g, col); ALPHA = a * (kind == 5 ? 1.0 : step(.08, lum));
}
