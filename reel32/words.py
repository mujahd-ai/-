# words with their times (seconds) -> text.js.  n plain, b strong, g gold, r red, h quoted hadith, H quoted gold, v verse, q the honorific
import json
Y=300
R="""If you don't pray, or you've drifted away
إذا@0:r أنت@.38:r ما@.66:r تصلي@.78:g / أو@1.24 منقطع@1.72 عن@2.2 الصلاة@2.36:g
Hear these two words from me
اسمع@3.01 منّي@3.36 هالكلمتين@3.66:g
This video is no coincidence
هالفيديو@4.35 مو@4.87 صدفة@5.13:g
Allah chose you to hear it, so don't waste the chance
الله@5.68:g اختارك@5.96 تسمعه@6.51 / فلا@6.92 تضيّع@7.3 الفرصة@7.76:g
So we all return to Allah
ونرجع@8.42 كلّنا@8.91 لله@9.31:g
and return to prayer
ونرجع@9.93 نصلّي@10.42:g
If I asked you now:
لو@10.86 سألتك@11.4 الحين:@11.88
Why don't you pray?
ليش@12.28:g ما@12.8 تصلّي؟@12.9
The answer is one of two
الجواب@13.32 واحد@14.1 من@14.48 اثنين@14.6:g
Either you don't accept the prayer at all
يا@15.06 إنّك@15.23 ما@15.53 تعترف@15.69:r / بالصلاة@16.05 أصلًا@16.55
or you're just too lazy for it
يا@16.87 إنّك@17.32 متكاسل@17.64:g عنها@18.16
The first case
الحالة@18.65 الأولى@18.99:g
The one who denies it and says it isn't obligatory
اللي@19.65 ينكر@19.89:r الصلاة@20.17 / ويقول@20.75 ما@21.05 هي@21.2 واجبة@21.37
this is disbelief by consensus of the scholars
هذا@21.75 كفر@22.29:r / بإجماع@22.81 العلماء@23.41
May Allah protect us
الله@24.02:g يعافينا@24.24
But today is about the second case
بس@24.78 كلامنا@25.2 اليوم@25.56 / عن@25.98 الحالة@26.16 الثانية@26.48:g
The one who accepts the prayer
اللي@27.2 يعترف@27.43 بالصلاة@27.75:g
but is lazy about it and leaves it
بس@28.55 يتكاسل@28.75:g عنها@29.25 / ويتركها@29.55:r
And this is a serious state. Why?
وهذي@30.25 حالة@30.59 صعبة@30.97:r / ليش؟@31.45
Because leaving prayer is among the greatest sins
لأنّ@32.33 ترك@32.6 الصلاة@32.86 / من@33.44 أكبر@33.6 الكبائر@34.14:r
And every prayer you miss
وكلّ@34.83 صلاة@35.13:g تفوّتها@35.51
is a grave sin
ذنب@36.2 عظيم@36.57:r
Some scholars even said:
لدرجة@37.22 إنّ@37.77 من@37.91 العلماء@38.07:g / من@38.55 قال:@38.69
Leaving prayer
ترك@38.97 الصلاة@39.52:g
is graver to Allah than adultery and theft
أعظم@40.21:r عند@40.6 الله@40.74 / من@41.1 الزنا@41.3 والسرقة@41.68
Listen to what Allah says in the Qur'an
واسمع@42.34 وش@42.9 يقول@43.02 الله@43.3:g / في@43.58 القرآن@43.72:g
“Then came after them successors who neglected prayer and followed desires” | مريم: ٥٩
فَخَلَفَ@44.41:v مِنۢ@44.76:v بَعۡدِهِمۡ@45.04:v خَلۡفٌ@45.58:v / أَضَاعُواْ@46.0:v ٱلصَّلَوٰةَ@46.62:v وَٱتَّبَعُواْ@47.2:v ٱلشَّهَوَٰتِ@47.76:v
What is their end, O Lord?
وش@48.46 مصيرهم@49.0:r يا@49.54 رب؟@49.7
“so they will meet ghayy” | مريم: ٥٩
فَسَوۡفَ@50.14:v يَلۡقَوۡنَ@50.55:v غَيًّا@51.17:v
And ghayy? Ibn Mas'ud said:
وغيّ؟@51.71:r قال@52.9 / ابن@53.13 مسعود:@53.31:g
a valley in Hell
وادٍ@53.97 في@54.4 جهنّم@54.66:r
Imagine having a place there
تخيّل@55.33 لك@55.69 مكان@55.91 هناك@56.21:r
Doesn't that frighten you?
ما@56.88 يخوّفك@57.06:r هذا؟@57.58
The second:
والثانية:@57.84:g
The people of Paradise ask about the people of the Fire
أهل@58.98 الجنة@59.24:g جالسين@59.7 / يسألون@60.08 عن@60.48 أهل@60.66 النار@60.9:r
“What put you into Saqar?” | المدّثر: ٤٢
مَا@61.33:v سَلَكَكُمۡ@61.61:v / فِي@62.17:v سَقَرَ@62.35:v
What brought you to Saqar?
وش@63.0 اللي@63.23 ودّاكم@63.37 سقر؟@63.77:r
And the first answer they gave:
وأوّل@64.34 جواب@64.76:g قالوا:@65.18
“We were not of those who prayed” | المدّثر: ٤٣
لَمۡ@65.58:v نَكُ@66.15:v / مِنَ@66.47:v ٱلۡمُصَلِّينَ@66.67:v
We did not pray
ما@67.57 كنّا@67.76 نصلّي@67.96:r
Doesn't that frighten you?
ما@68.59 يخوّفك@68.75:r هذا؟@69.25
And the third:
والثالثة:@69.57:g
“So woe to those who pray, who are heedless of their prayer” | الماعون: ٤-٥
فَوَيۡلٌ@70.87:v لِّلۡمُصَلِّينَ@71.33:v / ٱلَّذِينَ@72.25:v هُمۡ@72.67:v عَن@72.93:v صَلَاتِهِمۡ@73.11:v سَاهُونَ@73.71:v
Notice: these are people who do pray
انتبه@74.53:g هذول@75.2 / ناس@75.53 يصلّون@75.79:g
but they delay it until its time is gone
بس@76.52 يأخّرون@76.73:r الصلاة@77.17 / لين@77.63 يطلع@77.93 وقتها@78.23:r
and they take it lightly
ويتهاونون@78.81:r فيها@79.41
And this is their warning
وهذا@80.02 وعيدهم@80.41:r
So what about one who doesn't pray at all?
فكيف@81.12 باللي@81.6 / ما@81.84 يصلّي@81.98:r أصلًا؟@82.28
See which of them you are
فشوف@82.8 إنت@83.15 من@83.55 / أيّ@83.69 واحد@83.99:g فيهم@84.29
You should be afraid
لازم@84.72 تخاف@85.17:r
and you must return to prayer
ولازم@85.68 ترجع@86.2:g تصلّي@86.54:g
But prayer was never hard
بس@87.01 الصلاة@87.23:g عمرها@87.92 / ما@88.33 كانت@88.47 صعبة@88.79
It is what gives you rest
هي@89.27 الشي@89.43 / اللي@89.77 يريّحك@89.95:g
It lifts you from worldly worries to peace of heart
تطلّعك@90.79 من@91.27 هموم@91.41 الدنيا@91.71 / لراحة@92.21:g القلب@92.61:g
It is your charger
هي@93.12 الشاحن@93.29:g حقّك@93.79
It recharges you and restores your strength
تشحنك@94.45 من@94.89 جديد@95.01 / وترجّع@95.56 لك@96.0 طاقتك@96.19:g
You leave the world's noise
تطلع@96.89 من@97.25 زحمة@97.37 الدنيا@97.75
and stand before your Lord
وتوقف@98.4 قدّام@98.86 ربّك@99.26:g
so you find rest and calm
فترتاح@99.9:g وتطمئن@100.62:g
The Prophet ﷺ used to say to Bilal:
النبيُّ@101.51 ﷺ@101.84:q / كان@103.16 يقول@103.48 لبلال:@103.74
“Give us rest with it, O Bilal” | رواه أبو داود
«أرِحنا@104.26:h بها@104.94:H / يا@105.26:h بلال»@105.4:h
He didn't say: give us rest from it
ما@105.89 قال@106.1 أرِحنا@106.34 منها@106.8:r
He said: give us rest with it
قال@107.31 أرِحنا@107.59 بها@108.3:g
Five prayers a day
خمس@108.89:g صلوات@109.24 في@109.64 اليوم@109.74
in which you give your Lord His right
تعطي@110.14 فيها@110.48 / ربّك@110.72 حقّه@111.08:g
And Allah has no need of you or your prayer
والله@111.67:g غنيّ@112.03 عنك@112.29 / وعن@112.69 صلاتك@112.87
You are the one who needs it
إنت@113.49:g اللي@113.74 محتاجها@113.9:g
Before it is movements, prayer
الصلاة@114.57:g قبل@115.15 ما@115.47 / تكون@115.63 حركات@115.81
is spirit, calm, and peace of soul
هي@116.61 روح@116.76:g وطمأنينة@117.42:g / وراحة@118.35 نفس@118.75
Your Lord commanded you nothing
وربّك@119.13:g ما@119.84 / أمرك@120.06 بشي@120.42
except that your good is in it
إلا@120.98 وفيه@121.24 صلاحك@121.56:g
So why don't you pray?
فليش@122.09 ما@122.41 تصلّي؟@122.55:g
Fear for yourself, and return
خاف@122.99 على@123.27 نفسك@123.43 / وارجع@123.96:g
Me and you, let's not be among them
وأنا@124.57 ويّاك@124.9:g / ما@125.44 نبي@125.6 نكون@125.75 منهم@126.08:r"""
L=[l for l in R.split('\n') if l];J=[]
for e,a in zip(L[::2],L[1::2]):
    en,_,ref=e.partition(' | ');l=[]
    for ln in a.split(' / '):
        o=[]
        for w in ln.split():
            p=w.split('@');q=p[1].split(':');o.append([p[0],float(q[0]),q[1] if len(q)>1 else 'b'])
        l.append(o)
    k=l[0][0][2];J.append(dict(y=Y,b=999,en=en,l=l,k=k if k in 'hv' else 'k',ref=ref))
t=[w[1] for j in J for l in j['l'] for w in l];assert t==sorted(t)
for j,n in zip(J,J[1:]): j['b']=round(min(n['l'][0][0][1]-.06,j['l'][-1][-1][1]+2.2),2)
json.dump(J,open('text.js','w'),ensure_ascii=False);s=open('text.js').read();open('text.js','w').write('const T='+s+';');print(len(J))
