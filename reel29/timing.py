# source seconds -> film seconds: long pauses are shortened, the voice itself is untouched
CUTS=[(0,.30),(6.5,6.95),(19.2,19.7),(21.25,21.8),(25.15,25.5),(27.4,27.85),(31.7,32.2),(35.9,37.1),(40.6,41.2),(44.95,45.7),(47.95,48.45)]
END=53.45
def T(s): return s-sum(min(max(s-a,0),b-a) for a,b in CUTS)
DUR=T(END);FR=int(DUR*30)
KEEP=[(a,b) for a,b in zip([c[1] for c in CUTS],[c[0] for c in CUTS[1:]]+[END])]
# arabic, word times, english, end, gold words.  arabic None: the verse is built in the picture itself
W=[("كيف سوّلت للمسلمين أنفسهم",[.35,.7,1.24,2.04],"How did their own selves entice Muslims",3.35,[3]),
("أن يفرحوا ويحتفلوا بهذا اليوم",[3.55,4.05,4.76,5.6,6.02],"to rejoice and celebrate this day",7.25,[4]),
("اليوم الذي يعتقد فيه النصارى",[7.3,7.7,7.95,8.6,9.05],"the day on which Christians believe",9.72,[]),
("أنه قد وُلد لله عز وجل فيه ولده",[9.75,10.5,10.8,11.28,11.88,12.3,12.8,13.3],"that a child was born to Allah",14.2,[]),
("تعالى الله عما يقولون",[14.3,14.66,15.0,15.42],"Exalted is Allah above what they say",16.1,[0,1]),
("والمسلمون يقرؤون في كل يوم",[16.2,17.45,18.1,18.28,18.6],"Yet Muslims recite every single day",19.9,[4]),
("في قرآنهم وفي صلاتهم",[20.1,20.4,22.15,22.4],"in their Qur'an and in their prayers",23.1,[1,3]),
(None,[23.15],"“Say: He is Allah, the One",25.6,[]),(None,[25.75],"Allah, the Eternal Refuge",28.0,[]),(None,[28.1],"He neither begets nor is born",29.75,[]),(None,[29.8],"nor is there any equal to Him.”",32.1,[]),
("أليس هذا القرآن هو كلام الله؟",[32.4,32.9,33.3,34.05,34.3,34.9],"Is this Qur'an not the word of Allah?",37.2,[2]),
("أليس هذا الكتاب هو كلام الله؟",[37.4,37.86,38.18,38.8,39.04,39.66],"Is this Book not the word of Allah?",41.3,[2]),
("أليست هذه الآيات هي آيات الله؟",[41.5,41.95,42.24,43.16,43.46,44.0],"Are these verses not the verses of Allah?",45.7,[2]),
(None,[45.9],"“And who is more truthful than Allah in word?”",48.5,[]),(None,[48.7],"“And who is more truthful than Allah in speech?”",50.75,[]),
("فما لنا عباد الله؟ ما لنا؟",[50.92,51.34,51.68,52.14,52.48,52.8],"So what is wrong with us, servants of Allah?",99,[4,5])]
# while the surah is recited the camera is still and only the light moves
H0=int(T(24.4)*30);H1=H0+3*((int(T(32.2)*30)-H0)//3)
if __name__=='__main__': print(DUR,FR)
