// See-through stone is drawn after the room has been darkened (light.gdshader), so it is told how dark the room is and where the fire stands.
uniform float room = 1.0; uniform vec4 fire = vec4(0.0); uniform float fire_reach = 2.0;
vec3 in_fire(vec3 c, vec3 at) { vec3 d = fire.xyz - at; return c * (room + .55 * fire.w / pow(1.0 + dot(d, d) / (fire_reach * fire_reach), 1.35)); }
