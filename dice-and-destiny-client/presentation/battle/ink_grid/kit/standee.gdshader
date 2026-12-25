shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, alpha_to_coverage_and_one;
// a fighter that has no 3D model yet: its flat picture, cut out and stood on the board. col 0 = turned into chalk greys, 1 = its own colours, muted a little
uniform sampler2D pic : source_color, filter_linear_mipmap_anisotropic, repeat_disable; uniform float col = 0.0; uniform float fade = 0.0; uniform vec4 flash : source_color = vec4(1., 1., 1., 0.); uniform float flip = 0.0;
#include "../harm/harm.gdshaderinc"
varying vec3 skin_at;
void vertex() { skin_at = VERTEX; }
void fragment() { vec2 u = vec2(mix(UV.x, 1.0 - UV.x, flip), UV.y); vec4 c = texture(pic, u); ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = .42; ALPHA_ANTIALIASING_EDGE = .3; ALPHA_TEXTURE_COORDINATE = u * vec2(textureSize(pic, 0)); vec3 w = textureLod(pic, u, 3.0).rgb; float l = dot(c.rgb, vec3(.2126, .7152, .0722)), k = dot(w, vec3(.2126, .7152, .0722)); float g = clamp(pow(l * 1.5, .75) + (l - k) * 1.6, 0.0, 1.0); ALBEDO = mix(vec3(g) * vec3(.95, .94, .89), c.rgb * .85 + (c.rgb - w) * .35, col); ALBEDO = harmed(ALBEDO, skin_at, vec3(0.0, 0.0, 1.0), made_of(w, u), 0.0); ALBEDO = mix(ALBEDO, flash.rgb, flash.a) * (1.0 - fade); }
