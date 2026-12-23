shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// chalk on the floor. kind 0: ring under a creature, 1: path line (UV.x runs along it in squares), 2: arrow head, 3: soft dark pool under the feet
uniform int kind = 0; uniform vec4 tone : source_color = vec4(.31, .64, 1.0, 1.0); uniform float dashed = 0.0; uniform float now = 0.0; uniform float strong = 1.0; uniform sampler2D hatch : filter_linear_mipmap_anisotropic, repeat_enable;
void fragment() {
	float g = texture(hatch, UV * 2.3 + .17).r; float a = 0.0;
	if (kind == 0) { vec2 p = (UV - .5) * 2.0; float an = atan(p.y, p.x); float r = length(p) + .018 * sin(an * 3.0 + 1.0) + .012 * sin(an * 7.0); float w = fwidth(r); a = smoothstep(.075 + w, .055 - w * .5, abs(r - .86)) * (.62 + .5 * smoothstep(.3, .7, g)); a = max(a, .75 * smoothstep(.02 + w, .012, abs(r - .73)) * step(.35, fract(an * 2.2))); a = max(a, .035 * smoothstep(.9, .3, r)); }
	else if (kind == 1) { float y = abs(UV.y - .5) * 2.0; a = smoothstep(1.0, .55, y + (g - .5) * .5) * (.7 + .4 * g); if (dashed > .5) a *= smoothstep(.30, .36, abs(fract(UV.x * 2.5 - floor(now * 12.0) / 12.0 * .8) - .5) * 2.0 * .9); }
	else if (kind == 2) { vec2 p = UV; float s = min(p.x * .55, 1.0) - abs(p.y - .5); s = min(s, 1.0 - p.x); a = smoothstep(-.01, .03, abs(p.y - .5) < (1.0 - p.x) * .5 ? .03 : -.03) * (.75 + .4 * g); }
	else { float r = length((UV - .5) * 2.0); a = smoothstep(1.0, .1, r + (g - .5) * .35) * .62; }
	ALBEDO = kind == 3 ? vec3(.008) : tone.rgb; ALPHA = clamp(a, 0.0, 1.0) * tone.a * strong;
}
