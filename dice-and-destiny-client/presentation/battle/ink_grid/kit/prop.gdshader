shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, alpha_to_coverage_and_one;
// drawn cut-outs and drawn props: reeds, cliff edge. Black paper is empty.
uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform vec3 tone : source_color = vec3(.62, .60, .46); uniform float col = 0.0; uniform float sway = 0.0; uniform float now = 0.0; uniform float power = 1.0; uniform float fade_down = 0.0;
varying float hy; varying vec3 wp; uniform float earth = 0.0;   // earth 1: the cliff, moss hanging over its edge and brown soil under it
#include "weather.gdshaderinc"
#include "../harm/scars.gdshaderinc"
void vertex() { hy = VERTEX.y; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float s = floor(now * 12.0) / 12.0; vec3 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; VERTEX.x += sway * UV2.y * UV2.y * (sin(s * 1.3 + o.x * 1.7 + o.z) * .6 + sin(s * 2.9 + o.z * 2.3) * .25); }
void fragment() { vec4 c = texture(ink, UV); ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = .4; ALPHA_ANTIALIASING_EDGE = .3; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(ink, 0)); vec3 g = c.rgb * power; g *= 1.0 - fade_down * smoothstep(-.10, -1.15, hy); vec3 d = g * tone * 1.7; if (earth > 0.0) d = mix(d, weather(g * 1.1, wp, smoothstep(-.55, .0, hy), .25 + .5 * smoothstep(-.1, -.7, hy)), earth); ALBEDO = mix(g, d, col); if (earth < .01) ALBEDO = scarred(ALBEDO, wp, vec3(0.0)); }
