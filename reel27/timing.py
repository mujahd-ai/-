# source seconds -> film seconds: long pauses are shortened, the voice itself is untouched
CUTS=[(2.05,2.65),(7.8,8.5),(13.2,13.8),(16.05,16.6),(21.05,21.45),(24.7,25.1),(29.35,29.7),(31.95,32.65),(37.65,38.1),(40.65,41.2)]
END=45.92
def T(s): return s-sum(min(max(s-a,0),b-a) for a,b in CUTS)
DUR=T(END);FR=int(DUR*30)
KEEP=[(a,b) for a,b in zip([0]+[c[1] for c in CUTS],[c[0] for c in CUTS]+[END])]
W=[("هل سمعتم أيها المسلمون",[0,.24,.88,1.22],"Have you ever heard, O Muslims,",2.05,[]),
("أنَّ أحدًا من غير المسلمين",[2.78,2.98,3.38,3.66,4.06],"that anyone who is not Muslim",4.85,[]),
("احتفل بعيدٍ من أعيادكم؟",[4.92,5.85,6.5,6.9],"celebrated one of your Eids?",7.75,[3]),
("هل سمعتم ورأيتم نصرانيًّا",[8.7,9.05,9.6,10.3],"Have you ever seen a Christian",10.95,[3]),
("احتفل بعيد الفطر؟",[11.0,11.85,12.4],"celebrate Eid al-Fitr?",13.2,[2]),
("وقبل ذلك صام رمضان؟",[13.95,14.2,14.6,15.0],"and fast Ramadan before it?",16.05,[3]),
("هل سمعتم وشاهدتم يهوديًّا",[16.7,16.95,17.5,18.3],"Have you ever seen a Jew",18.93,[3]),
("احتفل بعيد الأضحى؟",[18.98,19.54,20.0],"celebrate Eid al-Adha?",21.05,[2]),
("وبعد ذلك ذبح الأضحية والقربان؟",[21.55,21.98,22.5,23.0,23.6],"and offer the sacrifice after it?",23.97,[3]),
("هل لحظتم بوذيًّا",[24.0,25.2,26.0],"Have you ever noticed a Buddhist",26.85,[2]),
("اتخذ يوم الجمعة عيدًا؟",[26.9,27.4,27.9,28.45],"take Friday as his Eid?",29.35,[2]),
("ما لنا عبادَ الله!",[29.85,30.05,30.6,31.1],"So what is wrong with us, servants of Allah?",31.95,[0,1]),
("نتبعهم ونقلدهم",[32.9,33.85],"We follow them and imitate them",34.85,[0,1]),
("بأعيادهم ومناسباتهم",[34.9,35.95],"in their festivals and occasions",37.65,[0]),
("وقد أعزَّنا الله بالإسلام",[38.3,38.65,39.1,39.55],"when Allah has honoured us with Islam!",40.12,[1,3]),
("هل لأجل أن نُرضي",[40.2,41.35,41.9,42.24],"Is it just to please",42.7,[3]),
("فلانًا وعلانًا",[42.76,43.46],"this person and that person",44.4,[0,1]),
("ونُسخط الرحمن؟",[44.5,45.0],"and displease the Most Merciful?",99,[0,1])]
if __name__=='__main__': print(DUR,FR)
