#!/bin/zsh
# go.sh <creature> steps... : prep fit align body atlas guide pen tiles pen2 paint moves export shots film
R=${0:A:h:h}; c=$1; shift; cd $R/creatures/$c || exit 1; P=$R/ink/py; L=$R/line; O=${O:-/private/tmp/claude-501/-Users-daddymere-games-Dice-and-Destiny-v2/51090cb8-5e12-4430-ab54-460a0ad351be/scratchpad}
[ -x $O/venv/bin/python ] || O=$R   # the picture maker: the temporary copy, or the one kept here
[ -d gd ] || { cp -R $L/gd gd; . /dev/null; $P -c "import cfg;s=open('gd/project.godot').read().replace('NAME',cfg.NAME);open('gd/project.godot','w').write(s)"; }
for s in $@; do case $s in
  prep|fit|align|body|settle|atlas|paint|export|cmp|moves) f=$L/$s.py; [ $s = moves ] && f=moves.py; PYTHONPATH=$L:$PWD $P $f || exit 1;;
  static) PYTHONPATH=$L:$PWD $P $L/export.py static;;
  guide|tiles) PYTHONPATH=$L:$PWD $P $L/views.py $s;;
  pen) d=$PWD; rm -f work/pen/*.png; (cd $O; venv/bin/python tools/gen.py klein $d/work/v1.json $d/work/pen 2>&1 | grep -E " s$|FAIL");;
  penmore) d=$PWD; (cd $O; venv/bin/python tools/gen.py klein $d/work/v1.json $d/work/pen 2>&1 | grep -E " s$|FAIL");;
  pen2) d=$PWD; (cd $O; venv/bin/python tools/gen.py klein $d/work/v2.json $d/work/pen2 2>&1 | grep -E " s$|FAIL"); PYTHONPATH=$L:$PWD $P $L/joinviews.py;;
  shots) read tx ty < <($P -c "import json;i=json.load(open('gd/m/info.json'));print(i['tx'],i['ty'])"); cp $L/gd/m/paper.png gd/m/; cp $L/gd/*.gd $L/gd/*.gdshader $L/gd/*.gdshaderinc $L/gd/g.sh gd/; rm -f gd/m/*.res(N); gd/g.sh import; for q in "shot=front" "shot=c1 col=1" "shot=r0 size=900x900 cols=4 cam=45,4,9,$tx,$ty,0;90,4,9,$tx,$ty,0;135,4,9,$tx,$ty,0;180,4,9,$tx,$ty,0;225,4,9,$tx,$ty,0;270,4,9,$tx,$ty,0;315,4,9,$tx,$ty,0;20,42,9,$tx,$ty,0" "shot=r1 col=1 size=900x900 cols=4 cam=45,4,9,$tx,$ty,0;90,4,9,$tx,$ty,0;135,4,9,$tx,$ty,0;180,4,9,$tx,$ty,0;225,4,9,$tx,$ty,0;270,4,9,$tx,$ty,0;315,4,9,$tx,$ty,0;20,42,9,$tx,$ty,0"; do gd/g.sh ${=q} & done; wait; PYTHONPATH=$L:$PWD $P $L/cmp.py;;
  mk) (cd gd; HOME=$R/gdhome /opt/homebrew/bin/godot --headless --path . --script res://mk.gd -- skin skin_c 2>&1 | grep memory);;
  sfx) PYTHONPATH=$L:$PWD $P $L/sfxk.py;;
  film) PYTHONPATH=$L:$PWD $P $L/film.py plan; PYTHONPATH=$L:$PWD $P $L/film.py sound & PYTHONPATH=$L:$PWD $P $L/film.py shoot; wait; PYTHONPATH=$L:$PWD $P $L/film.py join;;
esac; done
