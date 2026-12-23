"""Speak real MCP to the official server and time it."""
import asyncio,time,sys,json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
R=sys.argv[1]
async def main():
    p=StdioServerParameters(command=R+'/work/mcpenv/bin/python',args=['-m','blmcp'],env={'BLENDER_MCP_PORT':'9911','BLENDER_MCP_HOST':'localhost','PYTHONPATH':R+'/dl/mcp/official/mcp','PATH':'/usr/bin:/bin'})
    async with stdio_client(p) as (r,w):
        async with ClientSession(r,w) as s:
            await s.initialize(); t=await s.list_tools(); print('tools',len(t.tools))
            async def c(n,a):
                t0=time.time(); o=await s.call_tool(n,a); tx=' '.join(getattr(x,'text','<img>') for x in o.content); print(f'--- {n} {time.time()-t0:.2f}s err={o.isError}\n',tx[:700])
            await c('execute_blender_code',{'code':'import bpy\nbpy.ops.mesh.primitive_monkey_add()\nresult={"objs":[o.name for o in bpy.data.objects]}'})
            await c('get_objects_summary',{})
            await c('search_api_docs',{'query':'bake cycles normal selected to active cage'})
            await c('search_manual_docs',{'query':'cloth sewing springs'})
            await c('get_python_api_docs',{'identifier':'bpy.types.ClothSettings'})
            await c('get_screenshot_of_window_as_image',{})
asyncio.run(main())
