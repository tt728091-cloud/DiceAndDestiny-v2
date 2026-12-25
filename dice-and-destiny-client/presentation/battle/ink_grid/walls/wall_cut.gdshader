shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, alpha_to_coverage_and_one;
// grass, roots and twigs on a ruin (ink_ruins.gd): a flat cut-out before its stone. b of the sheet says what is there
#include "wall.gdshaderinc"
void fragment() { ALBEDO = wall(UV, COLOR.r * 2.0, CAMERA_POSITION_WORLD); ALPHA = texture(ink, UV).b; ALPHA_SCISSOR_THRESHOLD = .4; ALPHA_ANTIALIASING_EDGE = .3; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(ink, 0)); }
