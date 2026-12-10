import hashlib, html, json, re, sys, threading, time, urllib.error, urllib.parse, urllib.request, unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from bs4 import BeautifulSoup
from datetime import date
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from backend.app.services.package_compiler import compile_package_to_sqlite
CACHE=Path.home()/'.codex'/'cache'/'skymate-wikipedia-cuisine';CACHE.mkdir(parents=True,exist_ok=True)
LOCK=threading.Lock();LAST=0.0;UA='SkyMateOfflineGuide/1.0 (country cuisine sourcing; github.com/aadyam2006/skymate)'
LICENSE='https://creativecommons.org/licenses/by-sa/4.0/'
DEMONYMS={
 'Andorra':['andorran','catalan'],'Antigua and Barbuda':['antiguan','barbudan'],'Bahamas':['bahamian'],
 'Barbados':['bajan','barbadian'],'Belarus':['belarusian'],'Belize':['belizean'],'Benin':['beninese'],
 'Botswana':['botswanan','tswana'],'Burkina Faso':['burkinabe'],'Burundi':['burundian'],
 'Cabo Verde':['cape verdean','cape verde'],'Central African Republic':['central african'],'Chad':['chadian'],
 'Comoros':['comorian'],'Congo':['congolese'],'Democratic Republic of the Congo':['congolese','congo kinshasa'],
 'Côte d’Ivoire':['ivorian','ivory coast'],'Cyprus':['cypriot'],'Djibouti':['djiboutian'],'Dominica':['dominican island'],
 'Dominican Republic':['dominican republic','dominican'],'El Salvador':['salvadoran'],'Equatorial Guinea':['equatoguinean'],
 'Eritrea':['eritrean'],'Eswatini':['swazi','eswatini'],'Gabon':['gabonese'],'Gambia':['gambian'],
 'Georgia':['georgian'],'Ghana':['ghanaian'],'Guinea':['guinean'],'Guinea-Bissau':['bissau guinean'],
 'Guyana':['guyanese'],'Haiti':['haitian'],'Honduras':['honduran'],'Jamaica':['jamaican'],'Kenya':['kenyan'],
 'Kiribati':['i kiribati','gilbertese'],'Kuwait':['kuwaiti'],'Kyrgyzstan':['kyrgyz'],'Lesotho':['basotho'],
 'Liberia':['liberian'],'Libya':['libyan'],'Liechtenstein':['liechtensteiner'],'Luxembourg':['luxembourgish'],
 'Madagascar':['malagasy'],'Malawi':['malawian'],'Mali':['malian'],'Marshall Islands':['marshallese'],
 'Mauritania':['mauritanian'],'Mauritius':['mauritian'],'Micronesia':['micronesian'],'Moldova':['moldovan'],
 'Monaco':['monegasque'],'Montenegro':['montenegrin'],'Mozambique':['mozambican'],'Namibia':['namibian'],
 'Nauru':['nauruan'],'Nepal':['nepalese','nepali'],'Niger':['nigerien'],'Nigeria':['nigerian'],
 'North Korea':['north korean','korean'],'North Macedonia':['macedonian'],'Oman':['omani'],'Palau':['palauan'],
 'Palestine':['palestinian'],'Papua New Guinea':['papua new guinean'],'Qatar':['qatari'],'Rwanda':['rwandan'],
 'Saint Kitts and Nevis':['kittitian','nevisian'],'Saint Lucia':['saint lucian'],'Saint Vincent and the Grenadines':['vincentian'],
 'Samoa':['samoan'],'San Marino':['sammarinese'],'Sao Tome and Principe':['sao tomean'],'Saudi Arabia':['saudi'],
 'Senegal':['senegalese'],'Seychelles':['seychellois'],'Sierra Leone':['sierra leonean'],'Slovakia':['slovak'],
 'Slovenia':['slovenian'],'Solomon Islands':['solomon islander'],'Somalia':['somali'],'South Korea':['south korean','korean'],
 'South Sudan':['south sudanese'],'Sudan':['sudanese'],'Syria':['syrian'],'Tajikistan':['tajik'],'Tanzania':['tanzanian'],
 'Timor-Leste':['timorese'],'Togo':['togolese'],'Tonga':['tongan'],'Trinidad and Tobago':['trinidadian','tobagonian'],
 'Tunisia':['tunisian'],'Türkiye':['turkish'],'Turkmenistan':['turkmen'],'Tuvalu':['tuvaluan'],'Uganda':['ugandan'],
 'Ukraine':['ukrainian'],'United Arab Emirates':['emirati'],'United Kingdom':['british'],'United States':['american'],
 'Uruguay':['uruguayan'],'Vanuatu':['ni vanuatu'],'Vatican City (Holy See)':['vatican'],'Venezuela':['venezuelan'],
 'Yemen':['yemeni'],'Zambia':['zambian'],'Zimbabwe':['zimbabwean']}
def relevant_title(country,title):
 t=norm(title)
 if country=='Dominica' and 'dominican republic' in t:return False
 return any(norm(marker) in t for marker in [country,*DEMONYMS.get(country,[])])

def norm(s):return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower()).strip()
def clean(s):return re.sub(r'\s+',' ',html.unescape(str(s or '')).replace('\xa0',' ')).strip(' \t\r\n–—-:;,.')
def get_json(url):
 global LAST
 p=CACHE/(hashlib.sha256(url.encode()).hexdigest()+'.json')
 if p.exists():return json.loads(p.read_text(encoding='utf-8'))
 for attempt in range(6):
  with LOCK:
   wait=.7-(time.monotonic()-LAST)
   if wait>0:time.sleep(wait)
   LAST=time.monotonic()
  req=urllib.request.Request(url,headers={'User-Agent':UA,'Accept':'application/json'})
  try:
   with urllib.request.urlopen(req,timeout=40) as r:d=json.loads(r.read().decode())
   p.write_text(json.dumps(d,ensure_ascii=False),encoding='utf-8');return d
  except urllib.error.HTTPError as e:
   if e.code not in (429,500,502,503,504) or attempt==5:raise
   time.sleep(2+attempt*2)
  except Exception:
   if attempt==5:raise
   time.sleep(1+attempt)

def search_titles(country):
 aliases={'Côte d’Ivoire':'Cote d Ivoire','Congo':'Republic of the Congo','Micronesia':'Federated States of Micronesia','North Korea':'North Korea','South Korea':'South Korea','Türkiye':'Turkey','Sao Tome and Principe':'Sao Tome and Principe'}
 q=aliases.get(country,country)+' cuisine traditional dishes'
 u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode({'action':'query','list':'search','srsearch':q,'srlimit':10,'format':'json'})
 rows=get_json(u).get('query',{}).get('search',[])
 names=[x['title'] for x in rows]
 cn=norm(country)
 def score(t):
  n=norm(t);return (4 if 'cuisine' in n else 0)+(3 if any(w in n for w in ('food','dish')) else 0)+(6 if relevant_title(country,t) else 0)
 return sorted([t for t in names if relevant_title(country,t)],key=score,reverse=True)

def parse_foods(country,title):
 u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode({'action':'parse','page':title,'prop':'text','format':'json','formatversion':2})
 d=get_json(u)
 if d.get('error') or not d.get('parse'):return []
 soup=BeautifulSoup(d['parse']['text'],'html.parser'); sections=[]
 for h in soup.find_all(['h2','h3']):
  hn=norm(h.get_text(' ',strip=True))
  if not any(x in hn for x in ['food','dish','cuisine','meal','bread','soup','stew','dessert','snack','street food','staple','seafood','meat','side dish','ingredient']):continue
  level=int(h.name[1]);cur=h.parent if 'mw-heading' in (h.parent.get('class') or []) else h;parts=[]
  for node in cur.next_siblings:
   nh=node.find(['h2','h3']) if getattr(node,'name',None) else None
   if nh and int(nh.name[1])<=level:break
   parts.append(str(node))
  sections.append(BeautifulSoup(''.join(parts),'html.parser'))
 # Do not scan the whole article when no food section exists: that used to
 # turn timelines, people, places and citations into supposed dishes.
 if not sections:return []
 items=[];seen=set();stop={'edit','main course','main dish','food','cuisine','beverages','dessert','snacks','breakfast','dinner','lunch','restaurant','restaurants','food scarcity','history'}
 def add(name,raw,node=None):
  name=clean(name);key=norm(name)
  if len(name)<3 or len(name)>65 or key in seen or key in stop or re.search(r'[.!?]',name):return
  if re.search(r'\b(you can|you should|try to|known for|use fresh|where to|how to|is a |are a |take fresh|please|visitor|do not|cuisine)\b',name,re.I):return
  desc=clean(raw)
  if desc.lower().startswith(name.lower()):desc=desc[len(name):].lstrip(' –—-:;,.')
  if node and len(desc)<18:
   text=clean(node.get_text(' ',strip=True));desc=text.replace(name,'',1).lstrip(' –—-:;,.')
  if len(desc)<18:desc=f'{name} is listed in the country cuisine reference. Ingredients and recipes vary by region and venue.'
  seen.add(key);items.append({'name':name,'description':desc[:420]})
 for sec in sections:
  for li in sec.select('li'):
   raw=clean(li.get_text(' ',strip=True))
   if len(raw)<8:continue
   node=li.find(['b','strong'])
   if node:name=clean(node.get_text(' ',strip=True))
   else:
    a=li.find('a',href=re.compile(r'^/wiki/'))
    name=clean(a.get_text(' ',strip=True)) if a else ''
    if not name:
     m=re.match(r'^(.{2,70}?)(?:\s+[–—:]\s+|\s*\(([^)]{2,50})\))',raw)
     if not m:continue
     name=clean(m.group(1))
   add(name,raw,node)
  for node in sec.find_all(['b','strong','i','em']):
   name=clean(node.get_text(' ',strip=True));parent=node.find_parent(['li','p','dd']) or node.parent
   add(name,clean(parent.get_text(' ',strip=True)),node)
 return items

def work(entry):
 root=ROOT/'shared/packages'/entry['folder'];src=root/entry['manifest_file'];pack=json.loads(src.read_text(encoding='utf-8'));existing=pack.get('foods',[])
 if len(existing)>=8:return entry['country'],0,'already sufficient'
 titles=search_titles(entry['country']);title=next((t for t in titles if any(x in norm(t) for x in ['cuisine','traditional food','national dish'])),None)
 if not title:return entry['country'],0,'no cuisine article found'
 try:found=parse_foods(entry['country'],title)
 except Exception as e:return entry['country'],0,f'{title}: {e}'
 seen={norm(f.get('name','')) for f in existing};added=[]
 for f in found:
  if norm(f['name']) in seen:continue
  added.append({'id':norm(f['name']).replace(' ','_')[:64],'name':f['name'],'category':'Local food','description':f['description'],'where_to_try':f"Look for {f['name']} at restaurants and local markets in {entry['country']}; availability varies by region and season.",'dietary_notes':'Recipe and cross-contact details vary by venue. Ask about allergens and preparation before ordering.','source_id':'wikipedia_cuisine'})
  seen.add(norm(f['name']))
  if len(existing)+len(added)>=10:break
 if not added:return entry['country'],0,f'{title}: no usable dish list found'
 pack['foods']=existing+added
 url='https://en.wikipedia.org/wiki/'+urllib.parse.quote(title.replace(' ','_'),safe='()_,')
 hist=url.replace('/wiki/','/w/index.php?title=')+'&action=history'
 pack.setdefault('content_sources',[])
 pack['content_sources']=[x for x in pack['content_sources'] if x.get('id')!='wikipedia_cuisine']
 pack['content_sources'].append({'id':'wikipedia_cuisine','title':f'Wikipedia: {title} revision history','publisher':'Wikipedia contributors','url':url,'history_url':hist,'license':'CC BY-SA 4.0','license_url':LICENSE,'changes_made':'Selected dish names and short descriptions were summarized and structured for the offline food guide.','checked_on':date.today().isoformat()})
 src.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 db=src.with_name(pack['manifest']['checksum_file']);compile_package_to_sqlite(src,db);pack['manifest']['size_bytes']=db.stat().st_size;pack['manifest']['checksum_sha256']=hashlib.sha256(db.read_bytes()).hexdigest();src.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 return entry['country'],len(added),title

def main():
 idx=json.loads((ROOT/'shared/packages/index.json').read_text(encoding='utf-8'));entries=[p for p in idx['packages'] if p.get('coverage_scope')=='country'];results=[]
 with ThreadPoolExecutor(max_workers=2) as pool:
  fs=[pool.submit(work,e) for e in entries]
  for f in as_completed(fs):
   try:r=f.result()
   except Exception as ex:r=('unknown',0,str(ex))
   results.append(r);print(r,flush=True)
 (ROOT/'backend/scripts/country_cuisine_enrichment_report.json').write_text(json.dumps([{'country':c,'added':n,'source_or_issue':s} for c,n,s in results],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Countries with added dishes:',sum(n>0 for _,n,_ in results),'of',len(entries))
if __name__=='__main__':main()
