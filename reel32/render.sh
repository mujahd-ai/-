# python3 cut.py tr.txt; bash mix.sh 5; python3 words.py; node tex/make.js; bash render.sh   (resumes: finished frames are skipped)
export MB=3 DN=FAST
for i in 0 1 2 3; do TH=1 python3 film.py fr list=$i,4 0 1 ${SC:-42} ${SP:-6} >r$i.log 2>&1 & done; wait
for i in 0 1 2 3; do PART=$i,4 python3 post.py fr plates & done; wait
for i in 0 1 2 3; do PART=$i,4 python3 tween.py plates & done; wait
ls plates | wc -l; bash final.sh
