# bash mix.sh, then: bash render.sh
export MC=${MC:-/tmp/men25.pkl} MB=2 DN=FAST
for i in 0 1 2 3; do TH=1 python3 film.py fr2 $i 1418 4 48 3 >/dev/null 2>r$i.log & done; wait
for i in 0 1 2 3; do PART=$i,4 python3 post.py fr2 plates & done; wait
python3 fill.py; ls plates | wc -l; bash final.sh
