# words with their times (seconds) -> text.js.  b strong, g gold, r red, h hadith, H hadith gold
import json
Y=290
R="""Even once a month, say this dhikr
لو@0 مرة@.64:g واحدة@.94:g في@1.28 الشهر@1.36 / قول@1.76 هذا@2.08 الذكر@2.26:g
If you can't say it every day, night or week
إذا@2.64 ما@3.06 تقدر@3.18 تقولها@3.45 / في@3.90 اليوم@4.02:g أو@4.36 الليلة@4.44:g أو@4.78 الأسبوع@5.0:g
at least say it once a month
على@5.9 الأقل@6.0 قولها@6.30 / مرة@6.63:g في@6.88 الشهر@7.07:g
and secure this great reward
وتضمن@7.86 هذا@8.30 / الأجر@8.56:g العظيم@8.92:g
Hear the hadith of the Prophet ﷺ
اسمع@9.34 حديث@9.70 / النبيّ@9.92:g ﷺ@10.12:H
He ﷺ says: whoever says
يقول@11.14 ﷺ@11.74:H / «مَن@12.66:h قال:@12.84:h
There is no god but Allah, and Allah is the Greatest
لا@13.12:h إله@13.90:h إلا@14.30:h الله@14.60:H / واللهُ@14.94:H أكبر@15.24:H
There is no god but Allah alone
لا@15.72:h إله@16.26:h إلا@16.62:h الله@16.86:H / وحدَه@17.30:H
There is no god but Allah, He has no partner
لا@18.04:h إله@18.28:h إلا@18.66:h الله@18.94:H / لا@19.24:H شريكَ@19.38:H له@19.82:H
There is no god but Allah, His is the dominion and His is the praise
لا@20.02:h إله@20.52:h إلا@20.86:h الله@21.10:H / له@21.34:H الملكُ@21.66:H وله@22.04:H الحمد@22.32:H
There is no god but Allah, and no might nor power except with Allah
لا@23.16:h إله@23.36:h إلا@23.74:h الله@24.02:H / ولا@24.30:H حولَ@24.48:H ولا@24.76:H قوةَ@24.96:H إلا@25.36:H بالله@25.60:H
Whoever says them in a day, a night or a month
مَن@25.96:h قالها@26.38:h / في@26.86:h يومٍ@27.06:H أو@27.62:h ليلةٍ@28.14:H أو@28.68:h شهرٍ@29.16:H
then dies in that day, night or month
ثم@29.60:h مات@30.16:h في@30.46:h يومه@30.74:h / أو@31.24:h ليلته@31.62:h أو@32.10:h شهره@32.74:h
his sin is forgiven
غُفِرَ@33.24:H له@34.12:H ذنبُه»@34.42:H
Say it, even once a month
قلها@34.94 لو@35.76 / مرة@35.94:g في@36.22 الشهر@36.30:g
and secure forgiveness of your sins
تضمن@36.70 / مغفرة@37.30:g ذنوبك@37.74:g
O Allah, send blessings and peace upon the Messenger of Allah
اللهم@38.58 صلِّ@39.10:g وسلِّم@39.40:g / عليك@39.74 يا@39.98 رسول@40.04:g الله@40.32:g"""
L=[l for l in R.split('\n') if l];J=[]
for e,a in zip(L[::2],L[1::2]):
    en,_,ref=e.partition(' | ');l=[]
    for ln in a.split(' / '):
        o=[]
        for w in ln.split():
            p=w.split('@');q=p[1].split(':');o.append([p[0],float(q[0]),q[1] if len(q)>1 else 'b'])
        l.append(o)
    k=l[0][0][2];J.append(dict(y=Y,b=999,en=en,l=l,k=k if k in 'hv' else 'h' if k=='H' else 'k',ref=ref))
t=[w[1] for j in J for l in j['l'] for w in l];assert t==sorted(t)
for j,n in zip(J,J[1:]): j['b']=round(min(n['l'][0][0][1]-.06,j['l'][-1][-1][1]+2.2),2)
json.dump(J,open('text.js','w'),ensure_ascii=False);s=open('text.js').read();open('text.js','w').write('const T='+s+';');print(len(J))
