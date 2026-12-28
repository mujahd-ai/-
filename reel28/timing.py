# source seconds -> film seconds: long pauses are shortened, the voice itself is untouched
CUTS=[(0,.28),(4.05,4.6),(11.15,11.65),(13.1,13.6),(17.5,18.1),(19.5,20.0)]
END=27.16
def T(s): return s-sum(min(max(s-a,0),b-a) for a,b in CUTS)
DUR=T(END);FR=int(DUR*30)
KEEP=[(a,b) for a,b in zip([c[1] for c in CUTS],[c[0] for c in CUTS[1:]]+[END])]
W=[("استعدوا لرمضان",[.35,.95],"Prepare for Ramadan",1.66,[1]),
("كما استعدَّ أهل الدنيا للدنيا",[1.7,2.1,2.6,2.95,3.45],"as the people of this world prepare for the world",4.3,[4]),
("استعدوا لرمضان",[4.75,5.2],"Prepare for Ramadan",6.2,[1]),
("فما هي إلا ساعات وأيام",[6.3,6.8,7.1,7.45,8.0],"It is only a matter of hours and days",9.0,[3,4]),
("ويُعلَن دخول رمضان",[9.1,9.75,10.25],"until Ramadan is announced",11.6,[2]),
("فإن أدركناه",[11.75,12.1],"And if we live to reach it",13.6,[1]),
("فلنحمد الله على بلوغه",[13.85,14.4,14.8,15.15],"let us praise Allah for reaching it",18.1,[0,1]),
("فاغتنم رمضان",[18.3,18.75],"So make the most of Ramadan",20.0,[0]),
("ولا تجعل أخي المسلم",[20.1,20.45,21.05,21.3],"and do not let, my Muslim brother,",21.7,[]),
("رمضان هذا كغيره",[21.8,22.5,22.95],"this Ramadan be like any other",23.6,[0]),
("من الشهور والأيام والأعوام",[23.7,23.95,24.55,25.1],"of the months, days and years",25.8,[]),
("اغتنم ساعاته",[25.9,26.45],"Seize its hours",99,[0,1])]
if __name__=='__main__': print(DUR,FR)
