shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// the light from the eye, drawn with pen strokes: long lines that run along it and are redrawn twelve times a second
uniform float on = 0.0; uniform float head = 1.0; uniform float tail = 0.0; uniform float len = 6.0; uniform float wide = .062; uniform float now = 0.0; uniform float col = 0.0; uniform float cut = -1.0;
varying float mx;
float h(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
float n1(float x) { float i = floor(x); float f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(h(i), h(i + 1.0), f); }
void vertex() {
	mx = UV.x * len; float s = (UV.y - .5) * 2.0; vec3 a = (MODEL_MATRIX * vec4(0.0, 0.0, mx, 1.0)).xyz; vec3 d = normalize((MODEL_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz); vec3 v = normalize(CAMERA_POSITION_WORLD - a); vec3 r = normalize(cross(d, v));
	float w = wide * (1.0 + .55 * exp(-mx * 7.0) + .05 * mx) * 1.9; VERTEX = (inverse(MODEL_MATRIX) * vec4(a + r * s * w, 1.0)).xyz;
}
void fragment() {
	float t = floor(now * 12.0); float x = mx; float y = (UV.y - .5) * 2.0 * 1.9; y += .10 * (n1(x * 1.7 + t * 2.3) - .5) + .05 * (n1(x * 6.0 - t * 4.1) - .5); float a = abs(y); if (x > head * len || x < tail * len || on < .01) discard;
	float edge = on * (.80 + .16 * n1(x * 3.0 + t * 7.3 + step(0.0, y) * 31.0) + .10 * n1(x * 11.0 - t * 3.1 + step(0.0, y) * 13.0)); float core = edge * .46;
	float k = floor((y + 2.0) * 9.0); float seg = floor(x * 2.2 + h(k + t) * 5.0 - now * 9.0); float gap = step(.40 + .55 * smoothstep(core, edge * 1.55, a), h(k * 3.7 + seg * 1.31 + floor(t * .5)));
	float sw = .5 + .5 * n1(x * 4.0 + k * 9.0 + t); float ln = smoothstep(.40 + .34 * sw, .18 + .30 * sw, abs(fract((y + 2.0) * 9.0) - .5) * 2.0 * (.75 + .5 * smoothstep(core, edge, a))); float lum = 0.0;
	if (a < core) { lum = 1.0 - .42 * step(.80, h(k * 5.1 + seg * 2.3)) * ln; } else if (a < edge) { lum = max(ln * .85 * max(gap, .25), .16); } else { lum = ln * gap * .75 * step(a, edge * 1.75); }
	float tip = smoothstep(head * len, head * len - .35, x + .25 * h(k + t)); lum *= tip; if (lum < .10) discard;
	vec3 w = vec3(.90, .90, .86) * lum * lum; float q = 1.0 - smoothstep(core * .3, edge, a); vec3 g = mix(vec3(.050, .36, .165), vec3(.52, .92, .66), q * q) * lum * lum * 1.08; ALBEDO = (cut >= 0.0 && SCREEN_UV.x > cut) ? w : mix(w, g, col);
}
