S=/tmp/claude-0/s/968602898444/scratchpad/v26; export BC=$S/body.pkl PC=$S/parts3.pkl MC=/tmp/claude-0/s/968602898444/scratchpad/v25/men.pkl; cd /home/user/-/reel26
for i in 0 1 2 3; do TH=1 python3 film.py frames $i 627 4 66 5 >/dev/null 2>r$i.log & done; wait
for i in 0 1 2 3; do PART=$i,4 python3 post.py frames plates & done; wait; ls plates | wc -l; grep -h Error r?.log | grep -v CUEW | head; bash final.sh; ls -la insan.mp4
