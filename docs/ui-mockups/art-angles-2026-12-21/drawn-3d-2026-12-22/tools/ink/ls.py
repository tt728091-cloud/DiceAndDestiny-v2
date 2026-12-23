import bpy
p='/private/tmp/claude-501/-Users-daddymere-games-Dice-and-Destiny-v2/51090cb8-5e12-4430-ab54-460a0ad351be/scratchpad/regent/dl/hbm/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
with bpy.data.libraries.load(p) as (a,b): print([n for n in a.objects if 'spine' not in n and 'distal' not in n and 'metatarsal' not in n and 'metacarpal' not in n and 'middle.' not in n and 'proximal' not in n and 'teeth' not in n.lower()])
