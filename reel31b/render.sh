# bash mix.sh; python3 words.py; bash render.sh   (resumes: finished frames are skipped)
export MB=1 DN=FAST
for i in 0 1 2 3; do TH=1 python3 film.py fr list=$i,4 ${SC:-50} ${SP:-4} >r$i.log 2>&1 & done; wait
for i in 0 1 2 3; do PART=$i,4 python3 post.py fr plates & done; wait
ls plates | wc -l; bash final.sh
