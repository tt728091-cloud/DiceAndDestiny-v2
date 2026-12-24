shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled, fog_disabled;
// Stone drawn in chalk on black. COLOR: r = which slab picture (0..15)/16, g = own lightness, b = 1 on the worn rim, a = 1 top / 0 side. UV = place on the slab, UV2 = place on the board in squares.
uniform sampler2D slabs : filter_linear_mipmap_anisotropic, repeat_disable;   // 4 x 4 slab tops: r chalk lines, g damp and wear
uniform sampler2D stone : filter_linear_mipmap_anisotropic, repeat_enable;    // rough stone for the sides: r chalk, g wear
uniform sampler2D hatch : filter_linear_mipmap_anisotropic, repeat_enable;    // pen strokes for shadows
uniform sampler2D marks : filter_nearest, repeat_disable;                     // one dot per square: colour of the wash, how strong
uniform vec2 cells = vec2(12.0, 9.0);
uniform vec3 base : source_color = vec3(.175, .175, .172); uniform vec3 chalk : source_color = vec3(.80, .785, .73);
uniform vec3 tint_a : source_color = vec3(.135, .152, .155); uniform vec3 tint_b : source_color = vec3(.180, .168, .146); uniform vec3 chalk_c : source_color = vec3(.70, .675, .60);
uniform float pen = .75;                                                       // how much of the shading is pen strokes
uniform float col = 0.0; uniform float line = .62; uniform float now = 0.0; uniform float grid = 1.0;
varying vec3 wp; varying vec3 wn; uniform float dyed = .75;
#include "weather.gdshaderinc"
#include "../harm/scars.gdshaderinc"
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); }
vec2 turned(vec2 p, float a) { float s = sin(a), c = cos(a); return vec2(c * p.x - s * p.y, s * p.x + c * p.y); }
float edge_line(float d, float w) { float a = fwidth(d) * .9; return smoothstep(w + a, w - a, abs(d)); }
void fragment() {
	ROUGHNESS = 1.0; float top = COLOR.a; vec4 w = texture(stone, wp.xz * .19); vec4 t; vec2 e = min(UV, 1.0 - UV); float m = min(e.x, e.y);
	if (top > .5) { float k = floor(COLOR.r * 16.0 + .5); vec2 u = clamp(UV, .006, .994); t = textureGrad(slabs, (vec2(mod(k, 4.0), floor(k * .25)) + u) * .25, dFdx(UV) * .25, dFdy(UV) * .25); }
	else { vec3 n = abs(wn); t = texture(stone, (n.x > n.z ? wp.zy : wp.xy) * vec2(.55, .8) + COLOR.r * 7.0); }
	float lines = t.r; float wear = t.g;
	vec3 b = mix(base, mix(tint_a, tint_b, smoothstep(.40, .72, w.g * .7 + wear * .45)), col) * (.70 + .50 * COLOR.g); float k2 = floor(COLOR.r * 16.0 + .5);
	float light = .02 + .24 * wear + .22 * (COLOR.g - .5) + .30 * (w.g - .5) + .10 * smoothstep(.20, .0, m); float h = texture(hatch, top > .5 ? turned(wp.xz, (mod(k2, 5.0) - 2.0) * .22 + 1.57 * step(3.5, mod(k2, 5.0))) * .42 + k2 * .37 : (abs(wn.x) > abs(wn.z) ? wp.zy : wp.xy) * .3).r;
	float stroke = smoothstep(h - .10, h + .10, light); b *= mix(.80 + .40 * wear, .55 + .20 * wear, pen); b = mix(b, mix(chalk, chalk_c, col) * .34, stroke * .50 * pen); vec3 c = mix(b, mix(chalk, chalk_c, col), lines * line);
	float rim = COLOR.b * (.35 + .65 * step(.42, w.r + t.r * .5)); c = mix(c, mix(chalk, chalk_c, col) * .74, rim * .62 * top); if (top < .5) c *= .55;
	if (col > .002) c = mix(c, weather(c, wp, top > .5 ? smoothstep(.16, .0, m) * .55 + smoothstep(.45, .75, w.g) * .45 : .6, 0.0), dyed * col);   // moss creeps in from the joints
	c = mix(scarred(c, wp, top > .5 ? vec3(0.0, 1.0, 0.0) : wn), c, max(rim * .45, .22 * smoothstep(.06, .015, m)) * top);   // the squares stay readable under soot
	// coloured squares: a chalk wash, and one loose line round the whole patch
	if (grid > .5 && top > .5) {
		ivec2 o = ivec2(clamp(floor(UV2), vec2(0.0), cells - 1.0)); vec2 f = UV2 - vec2(o); vec4 s = texelFetch(marks, o, 0); float wob = (w.g - .5) * .06;
		if (s.a > 0.0) {
			float grain = .55 + .75 * smoothstep(.35, .75, texture(hatch, wp.xz * .9).r); c = mix(c, s.rgb * (.22 + .55 * lines + .22 * stroke) + c * .30, s.a * .55 * grain); float l = 0.0; vec4 n; float a = .040;
			n = o.x > 0 ? texelFetch(marks, o + ivec2(-1, 0), 0) : vec4(0.0); if (distance(n, s) > .06) l = max(l, edge_line(f.x - a + wob, .020));
			n = o.x < int(cells.x) - 1 ? texelFetch(marks, o + ivec2(1, 0), 0) : vec4(0.0); if (distance(n, s) > .06) l = max(l, edge_line(1.0 - f.x - a - wob, .020));
			n = o.y > 0 ? texelFetch(marks, o + ivec2(0, -1), 0) : vec4(0.0); if (distance(n, s) > .06) l = max(l, edge_line(f.y - a + wob, .024));
			n = o.y < int(cells.y) - 1 ? texelFetch(marks, o + ivec2(0, 1), 0) : vec4(0.0); if (distance(n, s) > .06) l = max(l, edge_line(1.0 - f.y - a - wob, .024));
			c = mix(c, pow(s.rgb, vec3(.8)), l * min(1.0, s.a * 1.6));
		}
	}
	ALBEDO = c;
}
void light() {
	if (LIGHT_IS_DIRECTIONAL) { float d = 1.0 - ATTENUATION; float h = texture(hatch, wp.xz * .26 + .5).r; float ink = smoothstep(h - .08, h + .08, d * .82) * step(.02, d); DIFFUSE_LIGHT += vec3(mix(1.0, .12, ink)) * (1.0 - d * .45); }
	else { float d = (1.0 - ATTENUATION) * min(SPECULAR_AMOUNT, 1.0); float h = texture(hatch, wp.xz * .31 + .2).r; DIFFUSE_LIGHT *= 1.0 - d * mix(.80, .97, smoothstep(h - .1, h + .1, d * 1.1)); }   // a fire's shadows: it only takes light away (ink_fireball.gd)
}
