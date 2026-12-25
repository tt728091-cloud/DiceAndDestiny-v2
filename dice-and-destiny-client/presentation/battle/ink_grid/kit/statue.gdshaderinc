// The stone of the drawn pillars and wall blocks: shared by the solid ones (statue.gdshader) and the see-through ones (../ghost.gdshader).
uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D tint : source_color, filter_linear_mipmap_anisotropic;
uniform float far = 1.0; uniform float bold = .7; uniform float open = .98; uniform float dim = .50;
#include "paint.gdshaderinc"
#include "weather.gdshaderinc"
#include "../harm/scars.gdshaderinc"
varying float hy; varying vec3 wp; varying vec3 wn; uniform float dyed = .85;   // dyed: how strongly moss, rust and sand show in colour
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; hy = wp.y; wn = mat3(MODEL_MATRIX) * NORMAL; }
// sx: across the screen, eye: where the camera is
vec3 stone(vec3 c, vec2 uv, float sx, vec3 eye) {
	vec3 w = texture(ink, uv, 2.6).rgb; c = mix(c, pow(clamp(c + (c - w) * bold, 0.0, 1.0), vec3(open)), far);
	vec4 t = texture(tint, uv); vec3 q = paint(c, t.rgb, t.a, sx); q = mix(q, weather(q, wp, 1.0 - smoothstep(.05, .75, hy), smoothstep(.15, .9, hy)), dyed * col * (1.0 - smoothstep(.40, .62, (max(t.r, max(t.g, t.b)) - min(t.r, min(t.g, t.b))) / max(max(t.r, max(t.g, t.b)), .02))));   // what was painted in a strong colour of its own (the rusty chain) keeps it
	vec3 n = normalize(wn); n *= dot(n, eye - wp) < 0.0 ? -1.0 : 1.0;   // the models carry theirs inside out
	return scarred(q * dim * (1.0 + .12 * col) * (.55 + .45 * smoothstep(0.0, .35, hy)), wp, n);   // the pillars stay darker than the creatures, and the same stone as the floor
}
