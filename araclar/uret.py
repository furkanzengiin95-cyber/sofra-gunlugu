#!/usr/bin/env python3
"""Yemek listesini üretir: python3 -I araclar/uret.py facts.jsonl
Kaynak: USDA FoodData Central (CC0), https://fdc.nal.usda.gov
facts.jsonl: huggingface.co/datasets/MouseWurX/knowledge-food-nutrition (USDA kopyası)"""
import json,re,sys,pathlib
A=pathlib.Path(__file__).resolve().parent;N={}
for l in open(sys.argv[1],encoding='utf8'):
    j=json.loads(l)
    if j['property'].startswith('nutrition: energy'):
        g=lambda k:(lambda m:float(m[1]) if m else None)(re.search(r'(?:^|, )'+k+r' ([\d.]+)',j['value']))
        N[j['piece'][4:]]=(j['thing'],g('energy'),g('protein'),g('fibre') or 0)
def usda(i):
    v=N[i]
    if v[1] is None or v[2] is None:raise SystemExit('eksik değer '+i)
    return v
I={a:b for a,b in(l.split() for l in open(A/'malzeme.txt'))}
YAG={'yag','tereyag'};html=(A.parent/'index.html');s=html.read_text(encoding='utf8');AD={'yag':'zeytinyağı','tereyag':'tereyağı','sogan':'soğan','sarimsak':'sarımsak','salca':'salça','havuc':'havuç','kmercimek':'kırmızı mercimek','ymercimek':'yeşil mercimek','fasulyetaze':'taze fasulye','ispanak':'ıspanak','patlican':'patlıcan','pirasa':'pırasa','balkabagi':'balkabağı','salatalik':'salatalık','pirinc':'pirinç','nisasta':'nişasta','kiyma':'kıyma','kiymayagsiz':'yağsız kıyma','danaetpismis':'dana eti (pişmiş)','kuzupismis':'kuzu (pişmiş)','kuzukiyma':'kuzu kıyma (pişmiş)','kuzu':'kuzu but (pişmiş)','tavukgogus':'tavuk göğsü','tavukpismis':'tavuk göğsü (pişmiş)','tavukbut':'tavuk but','tavukbutpismis':'tavuk but (pişmiş)','ciger':'ciğer (pişmiş)','sut':'süt','yogurt':'yoğurt','suzme':'süzme yoğurt','kasar':'kaşar','seker':'şeker','findik':'fındık','antep':'Antep fıstığı','cikolata':'çikolata','kayisi':'kuru kayısı','incir':'kuru incir','uzumkuru':'kuru üzüm','turp':'pancar','karideshas':'karides (pişmiş)','yulafkuru':'yulaf','tonsu':'ton balığı','misir':'mısır','ayvacig':'ayva','muzcig':'muz','iskembe':'işkembe','beyazpeynir':'beyaz peynir','mercimekpismis':'yeşil mercimek (pişmiş)','nohutpismis':'nohut (pişmiş)','kinoapismis':'kinoa (pişmiş)','kirmizilahana':'kırmızı lahana'}
b=s.index('const F=`')+9;e=s.index('`',b);old={r.split('|')[0]:r.split('|') for r in s[b:e].split('\n')}
EV={'evhyumurta':100,'evsahan':105,'evtahinmuz':135,'pinarprotein':206,'evmercimek':360,'evtavuk':480,'evpilav':70,'evsalata':285,'evyumsalata':385,'bonfile':150,'tavuksis':150}
KT={'evhyumurta':'k','evsahan':'k','evtahinmuz':'k','evkurumeyve':'n','pinarprotein':'i','evmercimek':'c','evtavuk':'t','evpilav':'h','evsalata':'m','evyumsalata':'m','bonfile':'e','tavuksis':'t'}
r1=lambda x:('%.1f'%x).rstrip('0').rstrip('.')
out=['|'.join(old[k][:7]+[str(EV.get(k,'')),KT[k],'E','','']) for k in KT];seen=set(KT);rap=[];say=[]
for l in open(A/'yemekler.txt',encoding='utf8'):
    l=l.strip()
    if not l or l[0]=='#':continue
    i,ad,por,gr,et,kat,es,*m=l.split('|');m=''.join(m);gr=int(gr);assert i not in seen,i;seen.add(i);oil=0
    # eş anlamlı alanı boşsa satırda yine de '|' vardır
    if m.startswith('='):
        v=usda(m[1:]);k,p,f=(x*gr/100 for x in v[1:]);kay='U'+m[1:];rap.append((ad,v[0]))
    elif m.startswith('KAL'):k,p,f=map(float,m.split()[1:]);kay='G'
    else:
        k=p=f=0;kay='T';ham=0
        for x in m.split(','):
            n,g=x.split();g=float(g);v=usda(I[n]);k+=v[1]*g/100;p+=v[2]*g/100;f+=v[3]*g/100;ham+=g
            if n in YAG:oil+=v[1]*g/100
    rk=round(k) if k<100 else round(k/5)*5
    out.append('|'.join([i,ad,por,str(rk),r1(p),r1(f),et,str(gr),kat,kay,str(round(oil)) if oil else '',es]))
    say.append((ad,por,gr,rk,kay,'' if kay!='T' else ', '.join(AD.get(n,n)+' '+g+' g' for n,g in(x.split() for x in m.split(',')) if float(g))))
    if i in old and abs(rk-float(old[i][3]))>max(15,.12*float(old[i][3])):print('DEĞİŞTİ',ad,old[i][3],'->',rk,'P',old[i][4],'->',r1(p))
    pd=100*k/gr
    if pd>620 or p>gr*.4:print('BAK',ad,pd)
for i,r in old.items():
    if i not in seen:out.append('|'.join(r[:7]+['','i','G','','']));print('KORUNDU',i)
s=s[:b]+'\n'.join(out)+s[e:]
GJ=json.loads((A/'gorsel.json').read_text(encoding='utf8')) if (A/'gorsel.json').exists() else {}
im=[g for g in GJ if (A.parent/"gorsel"/(g+".webp")).exists()];assert all(g in seen or g in old for g in im),set(im)-seen-set(old)
ev={'evhyumurta':'hyumurta','evsahan':'sahan','evtahinmuz':'muz','evkurumeyve':'kincir','evmercimek':'mercimek','evtavuk':'ftavuk','evpilav':'pilav'}
s=re.sub(r"const IM=new Set\('[^']*'\.split\(' '\)\),IA=\{[^}]*\}",lambda _:"const IM=new Set('%s'.split(' ')),IA=%s"%(' '.join(im),json.dumps(ev,separators=(',',':'))),s,count=1)
html.write_text(s,encoding='utf8')
H=lambda x:str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;');names={o.split('|')[0]:o.split('|')[1] for o in out}
def kk(k,t):
    if k[0]=='U':return '<a href="https://fdc.nal.usda.gov/food-details/%s/nutrients">USDA %s</a>: %s'%(k[1:],k[1:],H(N[k[1:]][0]))
    return 'Genel değer, resmi kayıtla eşleşmedi' if k=='G' else H(t)
(A.parent/'kaynaklar.html').write_text("""<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Kaynaklar, Sofra günlüğü</title><style>:root{color-scheme:light dark}body{font:16px/1.5 system-ui,sans-serif;max-width:760px;margin:0 auto;padding:20px}li{margin:8px 0;overflow-wrap:anywhere}small{display:block;opacity:.75}a{color:inherit}</style><p><a href="./">Uygulamaya dön</a></p><h1>Kaynaklar</h1><h2>Yüzme</h2><p>Yakılan kalori, <a href="https://pacompendium.com/water-activities/">Compendium of Physical Activities</a> MET değerlerinden hesaplanır; dinlenirken zaten harcanan pay düşülür. Kaba bir tahmindir.</p><h2>Besin değerleri</h2><p>Tek malzemeli yiyeceklerin değerleri ABD Tarım Bakanlığı'nın <a href="https://fdc.nal.usda.gov/">FoodData Central</a> veritabanından gelir (CC0). Türk ev yemeklerinin çoğu orada yoktur. Onlar, aşağıda yazan standart tariften, malzemelerin USDA değerleriyle hesaplanır. Tarif ve porsiyon ağırlıkları bu uygulamanın varsayımıdır; senin tarifin farklıysa sonuç da farklı olur. Sebze, et ve bakliyat aksi yazmıyorsa çiğ ağırlıktır. Bazı Türk ürünleri en yakın karşılığıyla eşleştirildi, örneğin beyaz peynir için feta, kaşar için provolone.</p><ul>"""+''.join('<li><b>%s</b>, %s (%s g): %s kcal<small>%s</small></li>'%(H(a),H(p),g,k,kk(q,t)) for a,p,g,k,q,t in say)+"</ul><h2>Fotoğraflar</h2><p>Hepsi Wikimedia Commons'tan alındı, kare kırpılıp küçültüldü. Kırpılmış sürümler, fotoğrafın kendi lisansıyla paylaşılır.</p><ul>"+''.join('<li>%s: <a href="https://commons.wikimedia.org/wiki/%s">%s</a><small>%s, %s</small></li>'%(H(names[g]),H(GJ[g]['t'].replace(' ','_').replace('?','%3F')),H(GJ[g]['t'][5:]),H(GJ[g]['a'] or 'Yazar belirtilmemiş'),('<a href="%s">%s</a>'%(H(GJ[g]['lu']),H(GJ[g]['l'])) if GJ[g]['lu'].startswith('http') else H(GJ[g]['l']))) for g in im)+'</ul></html>\n',encoding='utf8')
if '-v' in sys.argv:print(*(a+' <= '+b[:80] for a,b in rap),sep='\n');print(*(k+' <= '+usda(v)[0][:70] for k,v in I.items()),sep='\n')
print(len(out),'yemek')
