# words with their times in source seconds -> text.js.  style: n plain, b strong, g gold, r warm red
import json
from timing import *
B=1310
C=[(B,1.62,"It’s just a tree",[[("مُجرّدُ",.55,'n'),("شجرة",.95,'b')]],'k'),
(B,4.7,"It’s just decoration",[[("مُجرّدُ",3.35,'n'),("زينة",3.85,'b')]],'k'),
(B,7.2,"It’s just one night",[[("مُجرّدُ",6.05,'n'),("ليلة",6.5,'b')]],'k'),
(B,10.2,"And whenever the yarn ran short…",[[("وكلّما",8.28,'b'),("نقصَ",8.85,'b'),("الخيط",9.3,'b')]],'k'),
(B,11.9,"I pulled",[[("سحبتُ",10.45,'g')]],'K'),
(B,14.5,"and never once asked",[[("ولم",12.65,'b'),("أسألْ",13.0,'b'),("مرّةً",13.55,'b')]],'k'),
(B,17.0,"where does it come from?",[[("من",14.85,'b'),("أينَ",15.0,'b'),("يأتي؟",15.35,'b')]],'k'),
(B,20.0,"It was…",[[("كانت…",18.7,'n')]],'k'),
(B,23.2,"my prayer rug",[[("سجّادتي",20.15,'g')]],'K'),
(890,27.75,"The Messenger of Allah ﷺ said",[[("قال",23.6,'b'),("رسولُ",24.1,'b'),("الله",24.5,'b'),("ﷺ",24.95,'q')]],'k'),
(640,34.95,"“The bonds of Islam will be undone, one by one… and the last of them is prayer.”",[[("«لتُنقَضَنَّ",28.0,'h')],[("عُرى",28.9,'h'),("الإسلام",29.25,'h')],[("عُروةً",30.65,'h'),("عُروةً…",31.2,'h')],[("وآخِرُهنّ",32.55,'H'),("الصلاة»",33.3,'H')]],'h',"رواه أحمد"),
(300,37.45,"It was never just one night",[[("لم",35.45,'b'),("تكنْ",35.65,'b'),("مُجرّدَ",36.02,'n'),("ليلة",36.6,'b')]],'k'),
(260,41.45,"It was the feast of those who say Allah has a son",[[("كانت",37.65,'b'),("عيدَ",38.0,'b'),("مَن",38.36,'b'),("يقول:",38.6,'b')],[("إنّ",39.65,'b'),("لله",39.9,'b'),("ولدًا",40.45,'b')]],'k'),
(330,45.0,"“He neither begets nor is born”",[[("﴿لَمۡ يَلِدۡ وَلَمۡ يُولَدۡ﴾",41.85,'v')]],'k',"الإخلاص: 3"),
(1270,48.3,"So a Muslim may not celebrate it",[[("فحرامٌ",45.65,'r'),("على",46.28,'b'),("المسلم",46.6,'b')],[("أن",47.08,'b'),("يحتفلَ",47.3,'b'),("به",47.95,'b')]],'k'),
(1330,50.85,"Allah gave us something better",[[("وقد",48.45,'b'),("أبدلَنا",48.84,'b'),("اللهُ",49.4,'b')],[("خيرًا",49.75,'b'),("منه",50.35,'b')]],'k'),
(1530,53.7,"“…and this is our Eid” — Bukhari & Muslim",[[("عيدَ",51.05,'g'),("الفطر",51.3,'g'),("وعيدَ",52.1,'g'),("الأضحى",52.6,'g')]],'e'),
(330,55.02,"Just one night…",[[("مُجرّدُ",54.15,'n'),("ليلة…",54.6,'n')]],'k'),
(330,99,"and not a single thread",[[("ولا",55.06,'b'),("خيط",55.25,'g')]],'K')]
J=[dict(y=c[0],b=T(c[1]) if c[1]<90 else 99,en=c[2],l=[[[w,round(T(s),3),k] for w,s,k in l] for l in c[3]],k=c[4],ref=c[5] if len(c)>5 else '') for c in C]
J[0]['l']=[[[w,0 if i==0 else .28,k] for i,(w,_,k) in enumerate(J[0]['l'][0])]]
open('text.js','w').write('const T='+json.dumps(J,ensure_ascii=False)+';')
