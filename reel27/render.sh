export MC=${MC:-/tmp/men25.pkl} MB=2
for i in 0 1 2 3; do TH=1 python3 film.py fr2 $i 1218 4 52 4 >/dev/null 2>r$i.log & done; wait
for i in 0 1 2 3; do PART=$i,4 python3 post.py fr2 plates & done; wait; ls plates | wc -l
bash final.sh
