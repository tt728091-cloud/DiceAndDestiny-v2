// How hot -> what colour. Everything that burns here has a temperature, in thousands of kelvin, and its colour is looked up (ink_fireball.gd, HEAT): black, deep red, orange, yellow, white, and blue where it is hottest.
// col 0: the same drawing without colour, only as bright.
#ifndef HAS_COL
uniform float col = 0.0;
#endif
uniform sampler2D heat_of : filter_linear, repeat_disable;
vec3 burn(float kilokelvin) { vec4 c = textureLod(heat_of, vec2(log(max(kilokelvin, .7) / .7) / log(16.0 / .7), .5), 0.0); return mix(vec3(.94, .92, .87) * c.a, c.rgb, col); }
