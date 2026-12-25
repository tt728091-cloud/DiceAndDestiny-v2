shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
// a drawn wall. ink_walls.gd turns it into a see-through one while the camera is behind it
#include "wall.gdshaderinc"
void fragment() { ALBEDO = wall(UV, COLOR.r * 2.0, CAMERA_POSITION_WORLD); }
