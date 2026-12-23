s=open('tools/packs.py').read()
s=s.replace("[f(m,*P4[i],h*(k if top else 1)) for i,(m,h) in enumerate(M)]","[f(m,*P4[i],h*(k if top else 1),**({'disc':False} if m=='m-sinew-walker' else {})) for i,(m,h) in enumerate(M)]")
open('tools/packs.py','w').write(s)
