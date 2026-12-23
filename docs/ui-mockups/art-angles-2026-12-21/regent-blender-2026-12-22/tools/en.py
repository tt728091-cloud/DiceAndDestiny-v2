import bpy
bpy.context.preferences.system.use_online_access=False
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mcp"); bpy.ops.wm.save_userpref(); print("ENABLED")
