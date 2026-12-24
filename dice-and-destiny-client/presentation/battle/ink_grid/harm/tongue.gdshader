shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, blend_premul_alpha;
// One flame on a body: it licks up from where it clings, tears off and is gone. INSTANCE_CUSTOM: which drawing, how far through its life, how hot (thousands of kelvin), seed. Hottest low in its middle, cooler towards the edges and the tip, then soot.
uniform sampler2D sheet : filter_linear_mipmap, repeat_disable; uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable; uniform float beat = 0.0; uniform float through = 1.0;   // through: how much of it shines through thick smoke
#include "../fireball/heat.gdshaderinc"
varying flat vec4 how;
float h(float n) { return fract(sin(n * 78.233) * 43758.5453); }
void vertex() { how = INSTANCE_CUSTOM; }
void fragment() {
	float up = 1.0 - UV.y; float k = beat + how.w * 97.0; vec2 p = UV; p.x += (sin(up * 7.0 - k * 1.3) * .045 + sin(up * 17.0 - k * 2.1) * .018) * smoothstep(.05, .7, up); if (h(how.w * 7.0) > .5) p.x = 1.0 - p.x;
	vec2 cell = vec2(mod(how.x, 4.0), floor(how.x * .25)); vec2 size = vec2(.25, .5); vec2 q = (cell + clamp(p, .01, .99)) * size; vec3 s = textureGrad(sheet, q, dFdx(UV) * size, dFdy(UV) * size).rgb;
	float grown = smoothstep(0.0, .22, how.y); float torn = smoothstep(.45, 1.0, how.y); float f = s.b * smoothstep(torn * 1.15 - .25, torn * 1.15, up + (s.r - .5) * .3) * smoothstep(grown * 1.2, grown * 1.2 - .25, up);   // it comes up out of the skin, and its foot goes out first
	float heat = how.z * pow(f, .75) * mix(1.26, .50, smoothstep(.04, .88, up)) * (.80 + .40 * s.r); float z = texture(depth, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); float soft = smoothstep(-.02, .10, VERTEX.z - v.z / v.w);
	float a = smoothstep(.05, .32, f) * soft; if (a < .004) discard; ALBEDO = burn(heat * mix(.62, 1.0, through)) * a * through; ALPHA = a * .82 * smoothstep(.5, 1.0, through);
}
