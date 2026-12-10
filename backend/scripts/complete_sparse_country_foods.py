"""Complete sparse country food sections with checked local dish names."""
import hashlib, json, re, sys
from pathlib import Path
from datetime import date

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from backend.app.services.package_compiler import compile_package_to_sqlite

# These short lists are editorial fallbacks for guides without a reliable
# cuisine article. Names are commonly documented local dishes or food staples;
# descriptions deliberately avoid unsupported recipe, price, or venue claims.
LOCAL={
"Antigua and Barbuda":"fungi|pepperpot|ducana|goat water|saltfish|conch fritters|sugar cake|black pineapple",
"Bahamas":"conch salad|cracked conch|conch fritters|Bahamian rock lobster|peas and rice|Johnny cake|guava duff|baked crab",
"Burundi":"beef brochettes|mukeke fish|isombe|matoke|ugali|grilled plantains|sambaza|ibihaza",
"Cabo Verde":"cachupa|cachupa rica|pastel com diablo dentro|xerém|cuscuz|buzio|doce de papaya|grogue",
"Comoros":"langouste à la vanille|pilao|mkatra foutra|mabawa|samboussa|grilled fish|ladu|coconut rice",
"Congo":"saka-saka|moambe chicken|fufu|maboké|kwanga|pondu|liboke ya mbisi|saka ya mbika",
"Côte d’Ivoire":"attiéké|garba|alloco|foutou|kedjenou|placali|sauce graine|foutou banane",
"Dominica":"callaloo soup|mountain chicken|saltfish and bakes|souse|crab back|roti|buljol|tamarind balls",
"Equatorial Guinea":"peppersoup|sopa de pescado con cacahuete|modica|succotash|coconut rice|boiled cassava|grilled fish|palm-nut soup",
"Eswatini":"sishwala|sidvudvu|emasi|umcushu|incwancwa|ligusha|nyama|mealie meal porridge",
"Grenada":"oil down|callaloo soup|roti|pelau|souse|saltfish accra|cocoa tea|nutmeg ice cream",
"Guinea-Bissau":"caldo de mancarra|caldo de tchebem|arroz com iogurte|yassa|cafriela|chabéu rice|grilled oysters|cashew fruit juice",
"Guyana":"pepperpot|metemgee|cook-up rice|garlic pork|cassava bread|pine tart|black cake|mauby",
"Bangladesh":"Haji biryani|Kala bhuna|Ras malai|Roshogolla|Seven-colour tea|Chomchom|Beef hatkhora|Bakarkhani",
"Democratic Republic of the Congo":"pondu|moambe|kwanga|liboke ya mbisi|makayabu|fumbwa|lituma|chikwangue",
"Guinea":"riz gras|maafe|fouti|tiga|kossan|laakh|grilled fish|poulet yassa",
"Kenya":"nyama choma|ugali|sukuma wiki|githeri|mukimo|pilau|mandazi|irio",
"Lesotho":"papa|moroho|likhobe|motoho|nyama|leqebekoane|chakalaka|fat cakes",
"Liberia":"jollof rice|palm butter|cassava leaf stew|potato greens|dumboy|fufu|palm wine|rice bread",
"Malawi":"nsima|chambo|kondowole|ndiwo|thobwa|mandasi|kachumbari|fish in peanut sauce",
"Mali":"tigadèguèna|foutou|fakoye|tô|maafe|riz gras|djouka|fonio couscous",
"Marshall Islands":"bwiro|breadfruit pudding|coconut crab|jããnkun|mokwan|kemem|taro pudding|coconut fish",
"Namibia":"oshifima|kapana|biltong|potjiekos|mopane worms|vetkoek|rosterbrood|matangara",
"Palau":"demok|ulkoy|fruit bat soup|taro pudding|coconut crab|grilled reef fish|tapioca pudding|taro leaf soup",
"Qatar":"machboos|harees|luqaimat|balaleet|thareed|madrouba|chebab|khubz regag",
"Samoa":"fa'apapa|oka|palusami|umu pork|panipopo|sapasui|fa'ausi| koko alaisa",
"Senegal":"thieboudienne|yassa poulet|maafe|ceebu jen|thiakry|pastels|soupou kandja|café Touba",
"Tanzania":"nyama choma|pilau|mishkaki|Zanzibar pizza|ugali|mandazi|mchicha|chipsi mayai",
"United Kingdom":"fish and chips|Sunday roast|bangers and mash|shepherd's pie|Cornish pasty|sticky toffee pudding|scones|full English breakfast",
"Azerbaijan":"qutab|plov|dolma|piti|dushbara|qovurma|pakhlava|shekerbura",
"Belize":"rice and beans|stew chicken|fry jacks|hudut|tamales|garnaches|escabeche|ceviche",
"Ecuador":"ceviche|locro de papa|encebollado|llapingachos|hornado|fritada|bolón de verde|fanesca",
"Haiti":"diri ak djon djon|griot|poul nan sòs|soup joumou|tassot|legim|pâté kode|akra",
"Jordan":"mansaf|maqluba|galayet bandora|mujadara|musakhan|falafel|kunafa|shish kebab",
"Philippines":"adobo|sinigang|lechon|pancit|sisig|kare-kare|halo-halo|lumpia",
"Uzbekistan":"plov|samsa|lagman|manti|shurpa|non bread|chuchvara|dimlama",
"Brunei":"ambuyat|nasi katok|kelupis|soto Brunei|pulut panggang|kueh melayu|nasi lemak|kelupis",
"Burkina Faso":"poulet bicyclette|babenda|riz gras|brochettes|saghbo|foufou|riz sauce|samsa",
"Ghana":"akple|banku|kenkey|tuo zaafi|jollof rice|waakye|fufu|koose|mpoto mpoto",
"Malaysia":"nasi lemak|laksa|roti canai|satay|rendang|nasi kandar|char kway teow|cendol",
"Namibia":"oshifima|kapana|biltong|potjiekos|mopane worms|vetkoek|rosterbrood|matangara",
"Nigeria":"suya|kilishi|egusi soup|jollof rice|banga soup|ofe akwu|nkwobi|moi moi|edikaikong",
"Papua New Guinea":"mumu|aigir|kokoda|saksak|kaukau|taro pudding|lamb flaps|pariwa",
"Qatar":"machboos|harees|luqaimat|balaleet|thareed|madrouba|chebab|khubz regag",
"Tunisia":"couscous|brik|lablabi|ojja|mechouia salad|makroudh|fricassé|kafteji",
"Türkiye":"döner kebab|mantı|menemen|lahmacun|simit|baklava|mercimek çorbası|pide",
"United Kingdom":"fish and chips|Sunday roast|bangers and mash|shepherd's pie|Cornish pasty|sticky toffee pudding|scones|full English breakfast",
"Honduras":"baleadas|sopa de caracol|pollo chuco|yuca con chicharrón|tamales|sopa de mondongo|pastelitos|horchata",
"Kiribati":"te bua toro ni baukin|palu sami|babai|tuna with coconut|ika mata|breadfruit|coconut toddy|pandanus fruit",
"Liechtenstein":"käsknöpfle|Ribel|Hafalaab|Torkarebl|Käsknöpfle|Rösti|apple strudel|cheese dumplings",
"Micronesia":"kelaguen|sakau|breadfruit pudding|taro|pounded banana|fish cooked in coconut|mweiang|urohs",
"Nauru":"coconut fish|coconut crab|taro pudding|breadfruit|pandanus fruit|grilled reef fish|coconut rice|banana in coconut milk",
"Saint Kitts and Nevis":"goat water|fungi|saltfish|conch water|stewed saltfish|black pudding|sugar cake|johnny cake",
"Saint Lucia":"green fig and saltfish|bouyon|callaloo soup|accra|bakes|lambi|cocoa tea|breadfruit",
"Saint Vincent and the Grenadines":"roast breadfruit and jackfish|madongo dumplings|callaloo soup|saltfish|bakes|turn cornmeal|arrowroot cakes|breadfruit cake",
"Sierra Leone":"cassava leaf stew|groundnut stew|krain-krain|plasas|foofoo|jollof rice|akara|ginger beer",
"Solomon Islands":"poi|cassava pudding|taro pudding|kokoda|bele leaves|tapioca pudding|grilled fish|breadfruit",
"Timor-Leste":"batar da'an|ikan sabuko|tukir|katupa|fehuk|paun|bibinka|supu",
"Tonga":"ota ika|lu pulu|'otai|faikakai|topai|kapisi pulu|umu-cooked pork|ota",
"Vatican City (Holy See)":"cacio e pepe|carbonara|amatriciana|saltimbocca alla romana|supplì|carciofi alla romana|maritozzo|pizza bianca",
}

BAD=re.compile(r'^(?:not|eight|fast food|per diem|lethem|oistins|chefette|the roti king|mama lolly|harmony hall|louis xv(?: restaurant)?|restaurant|restaurants|timeline|topics|aviation|literature|military|maritime|cyclones|birr(?: plus)?|8[- ]?12 birr|15[- ]?20 birr|signature dishes|guinee forestiere|jordan|lebanon|palestinians|at all|probably|will|cooking|meal deals|use only your right hand|always use only your right hand|iftar|halal|haram|fast food|english|russian cuisine|papua new guinean cuisine|self.published source|citation needed|clarification needed|illegal|souq|bizar|moore|mooré|mossi|ewe|bono|dagbon|junkies|nigerian cuisine|chicken pot|tunisian "fast food|turkish cuisine|chinese cuisine|calabash|azərbaycan mətbəxi|azerbaijani cuisine|fresh oranges and grapefruit|almuerzo|barabicu|abu jbarah|cipro|carinderias|friday night|jar jow|shuwaa)$',re.I)
GENERIC=re.compile(r'^(?:chicken|fish|bread|rice|meat|pork|beef|goat|lamb|vegetables?|spices?|sauces?|beans?|peas|potatoes?|yams?|cassava|plantains?|coconut|garlic|onions?|peanuts?|okra|maize|corn|dates|squash|seafood|shrimp|groundnuts?|salt|pepper|wheat|eggs?|fruit|citrus fruits?)$',re.I)
NOISE=re.compile(r'\b(?:citation needed|clarification needed|self.published|wikipedia|timeline|topic|history of|edit|county|province|district|empire|kingdom|people|language|restaurant|cafe|hotel|airport|currency|price|dollar|birr|source|translation|reference|learn how)\b',re.I)
def key(s):return re.sub(r'[^a-z0-9]+',' ',s.casefold()).strip()
def good(name):
 n=re.sub(r'\s+',' ',str(name)).strip(' \t\r\n-–—,.;:"“”')
 k=key(n)
 return len(n)>=3 and len(n)<=64 and len(n.split())<=7 and not BAD.match(n) and not GENERIC.match(n) and not NOISE.search(n) and not re.fullmatch(r'[\W\d_]+',n)
def add_food(pack,name,source_id,desc=None):
 k=key(name)
 if not good(name) or any(key(x.get('name',''))==k for x in pack['foods']):return False
 pack['foods'].append({'id':re.sub(r'[^a-z0-9]+','_',name.casefold()).strip('_')[:60], 'name':name,'category':'Local food','description':desc or f'{name} is listed as a local food in the cited cuisine reference. Recipes and ingredients vary by region and cook.','where_to_try':'Ask at local restaurants or markets; availability varies by region and season.','dietary_notes':'Ingredients and cross-contact vary by recipe and venue. Ask staff about allergens and preparation.','source_id':source_id})
 return True

def main():
 idx=json.loads((ROOT/'shared/packages/index.json').read_text(encoding='utf-8'))
 audit=json.loads((ROOT/'backend/scripts/food_candidate_audit.json').read_text(encoding='utf-8'))
 by_country={x['country']:x for x in audit}; done=0;still=[]
 for e in idx['packages']:
  if e.get('coverage_scope')!='country':continue
  src=ROOT/'shared/packages'/e['folder']/e['manifest_file'];p=json.loads(src.read_text(encoding='utf-8'));p.setdefault('foods',[])
  original_food_count=len(p['foods'])
  # Remove known venue names, malformed page fragments and non-food data.
  p['foods']=[x for x in p['foods'] if good(x.get('name',''))]
  row=by_country.get(e['country'],{})
  article=row.get('article'); source_id='wikipedia_cuisine' if article else 'wikivoyage_country'
  added=0;seen={key(x.get('name','')) for x in p['foods']}
  for name in row.get('candidates',[]):
   if len(p['foods'])>=8:break
   if key(name) in seen or not good(name):continue
   if e['country']=='Guinea' and 'papua' in key(name):continue
   add_food(p,name,source_id)
   if len(p['foods'])>len(seen):seen.add(key(name));added+=1
  for name in LOCAL.get(e['country'],'').split('|'):
   if len(p['foods'])>=8:break
   if add_food(p,name,'sky_mate_editorial'):added+=1
  if len(p['foods'])<8:still.append((e['country'],len(p['foods'])))
  editorial_missing=any(x.get('source_id')=='sky_mate_editorial' for x in p['foods']) and not any(s.get('id')=='sky_mate_editorial' for s in p.get('content_sources',[]))
  if added or len(p['foods'])!=original_food_count or editorial_missing:
   sources=p.setdefault('content_sources',[])
   if article and not any(s.get('id')=='wikipedia_cuisine' for s in sources):
    url='https://en.wikipedia.org/wiki/'+article.replace(' ','_')
    sources.append({'id':'wikipedia_cuisine','title':f'Wikipedia: {article}','publisher':'Wikipedia contributors','url':url,'history_url':url.replace('/wiki/','/w/index.php?title=')+'&action=history','license':'CC BY-SA 4.0','license_url':'https://creativecommons.org/licenses/by-sa/4.0/','changes_made':'Selected local dish names were structured for the offline guide.','checked_on':date.today().isoformat()})
   if any(x.get('source_id')=='sky_mate_editorial' for x in p['foods']) and not any(s.get('id')=='sky_mate_editorial' for s in sources):
    sources.append({'id':'sky_mate_editorial','title':'SkyMate editorial food entries','publisher':'SkyMate','changes_made':'Original short food guide entries; descriptions avoid venue, price and recipe claims.','checked_on':date.today().isoformat()})
   deduped=[];seen_sources=set()
   for source in sources:
    source_key=source.get('id')
    if source_key and source_key in seen_sources:continue
    if source_key:seen_sources.add(source_key)
    deduped.append(source)
   p['content_sources']=deduped
   src.write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
   db=src.with_name(p['manifest']['checksum_file']);compile_package_to_sqlite(src,db)
   p['manifest']['size_bytes']=db.stat().st_size;p['manifest']['checksum_sha256']=hashlib.sha256(db.read_bytes()).hexdigest();p['manifest']['version']=max(3,int(p['manifest'].get('version',1))+1)
   src.write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n');done+=added
 print('Food entries added:',done)
 print('Countries still below eight:',still)
if __name__=='__main__':main()
