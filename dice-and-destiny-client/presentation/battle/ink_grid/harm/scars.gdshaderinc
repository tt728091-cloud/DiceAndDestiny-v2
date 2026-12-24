// What fires leave on the room: on any stone, for every surface of the room includes this (../ink_scars.gd sets it). It is
// worked out from where a spot lies in the room, so it runs on from the floor over a pillar to the wall behind it, and it
// needs nothing drawn for the single thing. Stone does not burn: it is sooted, more on the side towards the burst and
// further upwards than down, and its cracks glow until they have cooled. Before including it, declare `uniform float col`.
const int SCARS = 12; const int SCAR_SHADES = 6;
uniform int scars = 0;            // how many there are; 0: nothing below is worked out
uniform vec4 scar_at[SCARS];      // where it burst, and how far its soot reaches
uniform vec4 scar_is[SCARS];      // how much of it is there yet, how hot its cracks still are (thousands of kelvin), and its turn on the floor (cosine, sine)
uniform vec4 scar_shades[72];     // for each of them who stood in its way and kept the soot off what lies behind: middle x, z, half the width, height
uniform sampler2D scar_ground : filter_linear_mipmap_anisotropic, repeat_disable;   // on the floor: R soot thrown outward, G cracks, B grain
uniform sampler2D scar_sheet : filter_linear_mipmap_anisotropic, repeat_enable;     // on upright stone: R cracks, B uneven grain
#define HAS_COL
#include "../fireball/heat.gdshaderinc"
// c: the stone as drawn, p: its place in the room, n: which way it faces (0: every way, as thin things do)
vec3 scarred(vec3 c, vec3 p, vec3 n) {
	if (scars == 0) return c;
	vec2 dx = dFdx(p.xz), dy = dFdy(p.xz); bool lies = n.y > .6; vec2 u = abs(n.x) > abs(n.z) ? p.zy : p.xy; vec2 ux = dFdx(u), uy = dFdy(u);
	float left = 1.0; float cracks = 0.0; float glow_ = 0.0; float singed = 0.0; float pale = 0.0; bool seen = false; vec3 s = vec3(0.0); float tongues = 0.0; float fine = 0.0;
	for (int i = 0; i < scars; i++) {
		vec3 d = p - scar_at[i].xyz; float reach = scar_at[i].w; if (scar_is[i].x < .001 || dot(d.xz, d.xz) > reach * reach) continue;
		if (!seen) {
			seen = true; s = textureGrad(scar_sheet, u * .62, ux * .62, uy * .62).rgb; fine = textureGrad(scar_sheet, p.xz * .9 + p.y * .5, dx * .9, dy * .9).b;
			tongues = textureGrad(scar_sheet, u * vec2(.85, .13) + .3, ux * .85, uy * .13).b * .6 + textureGrad(scar_sheet, u * vec2(2.3, .30), ux * 2.3, uy * .3).b * .4;
		}
		// Whoever stood between has left a clean shape behind.
		float open_ = 1.0;
		for (int k = 0; k < SCAR_SHADES; k++) {
			vec4 b = scar_shades[i * SCAR_SHADES + k]; if (b.w <= 0.0) break;
			vec2 q = scar_at[i].xz; float w = clamp(dot(b.xy - q, d.xz) / max(dot(d.xz, d.xz), .0001), 0.0, 1.0); float off = distance(q + d.xz * w, b.xy) + (fine - .5) * .10; float high = mix(scar_at[i].y, p.y, w); float wide = b.z * mix(1.0, .55, smoothstep(.55, 1.0, high / b.w));   // narrower towards the head
			open_ *= 1.0 - (1.0 - smoothstep(wide * .85, wide * 1.10, off)) * smoothstep(.99, .93, w) * smoothstep(b.w + .06, b.w - .06, high);
		}
		float soot; float riven; float near; float edge = 0.0;
		if (lies) {
			mat2 turn = mat2(vec2(scar_is[i].z, scar_is[i].w), vec2(-scar_is[i].w, scar_is[i].z)); float r = length(d.xz) / (reach * .70); near = 1.0 - r;
			vec2 q = turn * d.xz / 4.4 + .5; vec3 g = textureGrad(scar_ground, q, turn * dx / 4.4, turn * dy / 4.4).rgb;
			// The light comes from the upper left: a crack has a pale lip on the far side, and ash lies thinly along the edge of the soot.
			vec2 lip = turn * vec2(.018, .018) / 4.4; edge = clamp(textureGrad(scar_ground, q - lip, turn * dx / 4.4, turn * dy / 4.4).g - g.g, 0.0, 1.0) * smoothstep(.95, .45, r) * .8;
			edge = max(edge, smoothstep(.30, .0, abs(g.r - .45)) * smoothstep(.12, .3, g.r) * smoothstep(.46, .62, fine) * .55);
			soot = max(smoothstep(.22, .55, g.r), clamp(1.10 - r * 1.20 + (fine - .5) * 1.6, 0.0, 1.0) * .52) * smoothstep(1.0, .84, r); riven = smoothstep(.16, .62, g.g) * smoothstep(1.0, .5, r);
		} else {
			float facing = dot(n, n) < .5 ? 1.0 : smoothstep(-.25, .50, dot(n, -normalize(d))); float up = d.y * (d.y > 0.0 ? .50 : .80); float r = length(vec3(d.x, up, d.z)) / reach; near = 1.0 - r;
			soot = smoothstep(.0, .42, (near - .12) * 1.9 + (tongues - .5) * 1.25) * facing; riven = smoothstep(.40, .80, s.r) * smoothstep(.25, .60, near + (s.b - .5) * .4) * facing;
		}
		open_ *= scar_is[i].x; soot *= open_; riven *= open_; left *= 1.0 - soot * .97; singed = max(singed, smoothstep(.0, .30, soot)); pale = max(pale, edge * open_); cracks = max(cracks, riven);
		glow_ = max(glow_, riven * scar_is[i].y * (.62 + .55 * near));
	}
	if (!seen) return c;
	// Singed brown at its edge; on the black only the drawing's strongest strokes are left, and a little pale ash.
	float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(c, l * mix(vec3(.80), vec3(1.05, .80, .58), col), singed * .8);
	float soot = 1.0 - left; c = mix(c, vec3(.0012, .0011, .0010) + l * vec3(1.0, .90, .82) * (lies ? .026 : .060), soot); c *= 1.0 - .90 * cracks; c = mix(c, vec3(.215, .20, .18), pale * .8);
	return c + (glow_ > .7 ? burn(glow_) * cracks * smoothstep(.7, 1.0, glow_) : vec3(0.0));
}
