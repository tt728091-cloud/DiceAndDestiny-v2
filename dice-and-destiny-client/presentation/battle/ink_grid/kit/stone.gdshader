shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled, fog_disabled;
// big hewn blocks, chalk on black. COLOR as in floor.gdshader; UV = place on the block's face
uniform sampler2D blocks : filter_linear_mipmap_anisotropic, repeat_disable;  // 2 x 2 block faces: r chalk drawing, g wear
uniform sampler2D slabs : filter_linear_mipmap_anisotropic, repeat_disable; uniform sampler2D stone : filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D hatch : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 base : source_color = vec3(.24, .24, .235); uniform vec3 chalk : source_color = vec3(.84, .825, .77); uniform vec3 tint_a : source_color = vec3(.185, .20, .20); uniform vec3 tint_b : source_color = vec3(.255, .228, .182); uniform vec3 chalk_c : source_color = vec3(.80, .765, .665);
uniform float col = 0.0; uniform float see = 1.0;   // see: below 1 the stone thins out into pen strokes, so what stands behind it can be seen
varying vec3 wp; varying vec3 wn; uniform float dyed = .85;
#include "weather.gdshaderinc"
#include "../harm/scars.gdshaderinc"
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); }
void fragment() {
	ROUGHNESS = 1.0; float k = floor(COLOR.r * 16.0 + .5); vec2 u = clamp(UV, .01, .99); vec4 w = texture(stone, wp.xz * .23 + wp.y * .31); vec4 t; float top = smoothstep(.55, .75, wn.y);
	if (top > .5) t = textureGrad(slabs, (vec2(mod(k, 4.0), floor(k * .25)) + u) * .25, dFdx(UV) * .25, dFdy(UV) * .25); else t = textureGrad(blocks, (vec2(mod(k, 2.0), floor(mod(k, 4.0) * .5)) + u) * .5, dFdx(UV) * .5, dFdy(UV) * .5);
	float side = smoothstep(-.3, .9, dot(wn, normalize(vec3(-.75, .35, .55)))); vec3 b = mix(base, mix(tint_a, tint_b, smoothstep(.40, .70, w.g)), col) * (.70 + .55 * COLOR.g) * mix(.30 + .55 * side, 1.12, top); float ln = t.r * mix(.42 + .30 * side, .62, top);
	float h = texture(hatch, (abs(wn.x) > .6 ? wp.zy : (top > .5 ? wp.xz : wp.xy)) * .46 + COLOR.r * 5.0).r; float light = .10 + .34 * side + .16 * top + .22 * (COLOR.g - .5) + .2 * (t.g - .6); float stroke = smoothstep(h - .07, h + .07, light); b *= .66; b = mix(b, mix(chalk, chalk_c, col) * .40, stroke * .5);
	vec3 c = mix(b, mix(chalk, chalk_c, col), ln); c = mix(c, mix(chalk, chalk_c, col) * .82, COLOR.b * (.35 + .65 * step(.40, w.r + t.r * .5)) * .75); c *= .55 + .45 * smoothstep(0.0, .5, wp.y); if (col > .002) c = mix(c, weather(c, wp, max(1.0 - smoothstep(.05, .75, wp.y), top * .55), smoothstep(.2, 1.0, wp.y) * (1.0 - top)), dyed * col);
	if (see < .999) { float q = texture(hatch, SCREEN_UV * vec2(3.0, 2.0)).r; if (q > see + (.55 * COLOR.b)) discard; }
	ALBEDO = scarred(c, wp, normalize(wn));
}
void light() { if (LIGHT_IS_DIRECTIONAL) { float d = (1.0 - ATTENUATION) * smoothstep(.5, .8, wn.y); float h = texture(hatch, wp.xz * .26 + .5).r; DIFFUSE_LIGHT += vec3(1.0 - .82 * d * smoothstep(h - .1, h + .1, .9)); } }
