"""Generate country-wide offline guides from Wikivoyage country/phrasebook pages.

Extracted guide text remains attributed and CC BY-SA 4.0. Descriptions are
shortened for mobile use, and each guide records the source page/history.
"""
import hashlib
import html
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from backend.app.services.package_compiler import compile_package_to_sqlite

if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')

TODAY=date.today().isoformat()
UA='SkyMateOfflineGuide/1.0 (country guide content reuse; github.com/aadyam2006/skymate)'
LICENSE='https://creativecommons.org/licenses/by-sa/4.0/'
ALIAS={
 'Bahamas':'Bahamas','Cabo Verde':'Cape Verde','Congo':'Republic of the Congo',
 "Côte d’Ivoire":"Côte d'Ivoire", "Côte d'Ivoire":"Côte d'Ivoire",'Eswatini':'Eswatini',
 'Brunei':'Brunei','Antigua and Barbuda':'Antigua and Barbuda','Georgia':'Georgia (country)',
 'Türkiye':'Turkey','Vatican City (Holy See)':'Rome/Vatican','Palestine':'Palestinian territories',
 'Sao Tome and Principe':'São Tomé and Príncipe',
 'Micronesia':'Federated States of Micronesia',
}
CACHE=Path.home()/'.codex'/'cache'/'skymate-wikivoyage-100'
CACHE.mkdir(parents=True,exist_ok=True)
_last_request=0.0
_request_lock=threading.Lock()

def http_json(url):
    global _last_request
    key=hashlib.sha256(url.encode()).hexdigest()+'.json'
    cp=CACHE/key
    if cp.is_file():
        try:return json.loads(cp.read_text(encoding='utf-8'))
        except Exception:cp.unlink(missing_ok=True)
    for attempt in range(7):
        global _last_request
        with _request_lock:
            wait=.65-(time.monotonic()-_last_request)
            if wait>0:time.sleep(wait)
            _last_request=time.monotonic()
        req=urllib.request.Request(url,headers={'User-Agent':UA,'Accept':'application/json'})
        try:
            with urllib.request.urlopen(req,timeout=45) as response:
                data=json.loads(response.read().decode('utf-8'))
            cp.write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
            return data
        except urllib.error.HTTPError as exc:
            if exc.code not in (429,500,502,503,504) or attempt==6:raise
            time.sleep(2**attempt)
        except Exception:
            if attempt==6:raise
            time.sleep(1+attempt)
    raise RuntimeError('Request retries exhausted')

def parse_page(title):
    params={'action':'parse','page':title,'prop':'text|sections','format':'json','formatversion':2}
    data=http_json('https://en.wikivoyage.org/w/api.php?'+urllib.parse.urlencode(params))
    if data.get('error'):raise RuntimeError(data['error'].get('info','Wikivoyage page unavailable'))
    return data['parse']['title'],BeautifulSoup(data['parse']['text'],'html.parser'),data['parse'].get('sections',[])

def section_html(soup,name):
    heading=soup.find(['h2','h3'],id=re.compile('^'+re.escape(name.replace(' ','_'))+'$',re.I))
    if not heading:
        heading=next((h for h in soup.find_all(['h2','h3']) if norm(h.get_text(' ',strip=True))==norm(name)),None)
    if not heading:return BeautifulSoup('', 'html.parser')
    parts=[]
    level=int(heading.name[1])
    # Current MediaWiki HTML wraps each heading in a .mw-heading div, so walk
    # siblings of that wrapper and stop at the next wrapper containing a peer
    # or higher-level heading.
    cursor=heading.parent if 'mw-heading' in (heading.parent.get('class') or []) else heading
    for node in cursor.next_siblings:
        next_heading=node.find(['h2','h3']) if getattr(node,'name',None) else None
        if next_heading and int(next_heading.name[1])<=level:break
        parts.append(str(node))
    return BeautifulSoup(''.join(parts),'html.parser')

def norm(s):
    return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower()).strip()

def slug(s):
    x=norm(s).replace(' ','_')
    return re.sub('_+','_',x).strip('_') or 'item'

def clean(s):
    s=html.unescape(str(s or '')).replace('\xa0',' ')
    return re.sub(r'\s+',' ',s).strip(' \t\r\n–—-:;,.')

def sentence(s,limit=420):
    s=clean(s)
    return s[:limit].rsplit(' ',1)[0] if len(s)>limit else s

def list_destinations(section,kind):
    output=[];seen=set()
    for li in section.select('li'):
        name_node=li.select_one('.listing-name')
        if name_node:
            name=clean(name_node.get_text(' ',strip=True))
        elif kind=='see':
            name_node=li.find(['b','strong']) or li.find('a')
            if not name_node:continue
            name=clean(name_node.get_text(' ',strip=True))
        else:
            continue
        name=re.sub(r'^\d+\s+','',name)
        if len(name)<2 or norm(name) in seen:continue
        seen.add(norm(name))
        clone=BeautifulSoup(str(li),'html.parser')
        for el in clone.select('.listing-coordinates,.geo,.listing-external-url,.noprint,.listing-hours,.listing-phone,.listing-address,.listing-map'):
            el.decompose()
        text=clean(clone.get_text(' ',strip=True))
        # Listings usually begin with coordinates, a list number and the place name.
        text=re.sub(r'^[-+]?\d{1,3}(?:\.\d+)?\s+[-+]?\d{1,3}(?:\.\d+)?\s+\d+\s+','',text)
        text=re.sub(r'^\d+\s+','',text)
        if text.lower().startswith(name.lower()):text=text[len(name):].lstrip(' –—-:')
        text=re.sub(r'^(?:[–—-]|\s)+','',text).strip()
        text=sentence(text,420)
        if not text:
            text=f'{name} is listed as a destination in the country guide. Check current local visitor information before traveling.'
        coords=None
        geo=li.select_one('.geo')
        if geo:
            try:coords={'lat':float(geo.select_one('.latitude').get_text()),'lng':float(geo.select_one('.longitude').get_text())}
            except Exception:pass
        output.append({'name':name,'description':text,'coordinates':coords,'category':kind})
    return output

def supplemental_destinations(soup, existing):
    """Capture linked entries from region/island lists that lack listing templates."""
    output=[];seen={norm(p['name']) for p in existing}
    for section_name in ('Regions','Islands','Cities','Towns','Other destinations','See'):
        section=section_html(soup,section_name)
        for a in section.select('a[href^="/wiki/"]'):
            if not a:continue
            name=clean(a.get_text(' ',strip=True))
            key=norm(name)
            if len(key)<3 or key in seen or key in {'edit','see also','main page'}:continue
            container=a.find_parent(['li','p','dd']) or a.parent
            clone=BeautifulSoup(str(container),'html.parser')
            for el in clone.select('.listing-coordinates,.geo,.noprint,.listing-hours,.listing-phone,.listing-address,.listing-map'):
                el.decompose()
            text=clean(clone.get_text(' ',strip=True))
            if text.lower().startswith(name.lower()):text=text[len(name):].lstrip(' –—-:')
            text=sentence(text,420)
            if len(text)<12:text=f'{name} is listed in the country guide. Check local visitor information for current access and transport details.'
            output.append({'name':name,'description':text,'coordinates':None,'category':'region' if section_name in ('Regions','Islands') else 'sight'})
            seen.add(key)
            if len(output)>=16:return output
    return output

def foods_from(section):
    out=[];seen=set()
    for li in section.select('li'):
        raw=clean(li.get_text(' ',strip=True))
        if len(raw)<12:continue
        name_node=li.find(['b','strong','i','em'])
        if name_node:
            name=clean(name_node.get_text(' ',strip=True))
        else:
            parts=re.split(r'\s+[–—]\s+|\s+-\s+|:\s+',raw,maxsplit=1)
            if len(parts)>=2:
                name=clean(parts[0])
            else:
                # Some guides present dishes as “Name (short explanation)”.
                match=re.match(r"^([\wÀ-ž][\wÀ-ž '\u2019-]{1,70}?)\s*\(([^()]*)\)",raw)
                if not match:continue
                name=clean(match.group(1))
        name=re.sub(r'^\d+\s+','',name)
        if not name or len(name)>90 or norm(name) in seen:continue
        seen.add(norm(name))
        desc=raw
        if raw.lower().startswith(name.lower()):desc=raw[len(name):].lstrip(' –—-:;,.')
        if len(desc)<12 and name_node:
            desc=clean(name_node.parent.get_text(' ',strip=True))[len(name):].lstrip(' –—-:;,.')
        if desc.startswith('(') and ')' in desc:
            desc=desc[1:desc.find(')')]
        desc=sentence(desc,420)
        if len(desc)<12:continue
        out.append({'name':name,'description':desc})
    # Some guides describe dishes as paragraphs with bold labels, not bullets.
    if len(out)<5:
        for b in section.find_all(['b','strong','i','em']):
                name=clean(b.get_text(' ',strip=True))
                if len(name)<3 or len(name)>90 or norm(name) in seen:continue
                parent=b.find_parent(['p','li','dd','div']) or b.parent
                text=clean(parent.get_text(' ',strip=True))
                desc=text.replace(name,'',1).lstrip(' –—-:;,.')
                if len(desc)<18:
                    desc=f'{name} is listed among foods in this country travel guide. Ask about ingredients and preparation locally.'
                seen.add(norm(name));out.append({'name':name,'description':sentence(desc,420)})
    if len(out)<5:
        for a in section.select('a[href^="/wiki/"]'):
            name=clean(a.get_text(' ',strip=True));key=norm(name)
            if len(name)<3 or len(name)>80 or key in seen or key in {'edit','see also','north african cuisine','cuisine'}:continue
            parent=a.find_parent(['p','li','dd']) or a.parent
            desc=clean(parent.get_text(' ',strip=True)).replace(name,'',1).lstrip(' –—-:;,.')
            if len(desc)<12:continue
            seen.add(key);out.append({'name':name,'description':sentence(desc,420)})
    # A number of country guides describe food in prose rather than bullets
    # (for example “local dishes include X, Y and Z”). Capture only names that
    # are explicitly named in those sentences; do not invent additional dishes.
    generic_foods={
        'food','foods','dish','dishes','meal','meals','cuisine','specialty','specialties',
        'chicken','fish','meat','rice','vegetables','fruit','fruits','snacks','soup','bread',
        'international food','local food','traditional food','western food','food and beverages',
        'vegetarian options','curry','curries','seafood','pasta','plantains','potatoes',
    }
    patterns=(
        r"(?:(?:local|traditional|national|popular|typical|regional|famous)\s+)?(?:dishes|foods|meals|specialties)\s+(?:such as|like|including|include|includes|are|is)\s+([^.;]+)",
        r"(?:(?:national|popular|local|traditional|typical)\s+)?dish\s+(?:is|called)\s+([^.;]+)",
        r"(?:must[- ]try|try|known for)\s+([^.;]+)",
        r"(?:the most common are|common are)\s+([^.;]+)",
    )
    for p in section.select('p,li'):
        raw=clean(p.get_text(' ',strip=True))
        if len(raw)<25:continue
        for pattern in patterns:
            for match in re.finditer(pattern,raw,re.I):
                fragment=match.group(1)
                fragment=re.split(r"\b(?:which|that|served|made|cooked|consists|are served|is served|will)\b",fragment,maxsplit=1,flags=re.I)[0]
                bits=re.split(r"\s*,\s*|\s+(?:and|or)\s+|\s*;\s*",fragment,flags=re.I)
                for bit in bits:
                    name=clean(bit)
                    name=re.sub(r"\s*\([^)]*\)\s*$",'',name).strip()
                    name=re.sub(r"^(?:the|a|an|including|such as)\s+",'',name,flags=re.I)
                    key=norm(name)
                    if not key or key in seen or key in generic_foods:continue
                    if len(name)<3 or len(name)>65 or len(name.split())>7:continue
                    if re.search(r"[.!?;:]|\b(?:there are|you can|restaurants|options|cuisines|variety of|eaten in|may be|can be|people|western|international)\b",name,re.I):continue
                    # Avoid adding plural produce/ingredients as separate dishes.
                    if key in {'banana','bananas','mango','mangos','peanuts','okra','garlic','onions','corn','tomatoes','pepper','spices'}:continue
                    seen.add(key)
                    out.append({'name':name,'description':sentence(raw,420)})
    return out

def phrasebook_from(country_soup,official_language):
    talk=section_html(country_soup,'Talk')
    talk_text=clean(talk.get_text(' ',strip=True))
    links=[]
    for a in talk.select('a[href]'):
        title=urllib.parse.unquote(a.get('href','').split('/wiki/')[-1]).replace('_',' ')
        if 'phrasebook' in title.lower():
            links.append((clean(a.get_text(' ',strip=True)),title))
    # Also try the destination's stated language and any specifically named
    # local languages. A dead link in the source article must not block these.
    aliases={'Bengali':'Bengali','Dutch':'Dutch','French':'French','Spanish':'Spanish','Portuguese':'Portuguese','Arabic':'Arabic','Persian':'Persian','Albanian':'Albanian','Armenian':'Armenian','Georgian':'Georgian','Hebrew':'Hebrew','Hungarian':'Hungarian','Greek':'Greek','Italian':'Italian','German':'German','Russian':'Russian','English':'English','Croatian':'Croatian','Bosnian':'Bosnian','Bulgarian':'Bulgarian','Algerian Arabic':'Arabic','Turkish':'Turkish','Malay':'Malay','Indonesian':'Indonesian','Khmer':'Khmer','Lao':'Lao','Thai':'Thai','Mandarin':'Chinese','Hindi':'Hindi','Urdu':'Urdu','Nepali':'Nepali','Swahili':'Swahili','Kiswahili':'Swahili','SiSwati':'Swazi','Swati':'Swazi','Jamaican Creole':'Jamaican Patois','Jamaican Patois':'Jamaican Patois','Yoruba':'Yoruba','Amharic':'Amharic','Hausa':'Hausa','Somali':'Somali','Wolof':'Wolof','Mandinka':'Mandinka','Fula':'Fula','Fulani':'Fulani'}
    candidates=[lang for lang in aliases if re.search(r'\b'+re.escape(lang)+r'\b',talk_text,re.I)]+re.split(r'[,;/()]',official_language)
    for lang in candidates:
        lang=clean(lang)
        for key,val in aliases.items():
            if norm(key)==norm(lang):
                links.append((lang,val+' phrasebook'))
                break
    if not links:return None,[]
    # Prefer the stated language, then try other locally spoken languages.
    target=norm(official_language)
    # Prefer a supported non-English local phrasebook when the destination
    # page says English is official but also documents a local language.
    has_local_language=any(norm(lang)!='english' for lang,_ in links)
    links.sort(key=lambda x:(
        0 if has_local_language and norm(x[0])!='english' else 1 if has_local_language else 0,
        0 if norm(x[0]) in target or target in norm(x[0]) else 1,
    ))
    title=None;soup=None;page=''
    page_aliases={
        'siswati phrasebook':['Swazi phrasebook'],
        'jamaican patois phrasebook':['Jamaican Patois phrasebook'],
        'french phrasebook':['French phrasebook'],
    }
    for _,candidate in links:
        variants=[candidate,*page_aliases.get(norm(candidate),[])]
        if not candidate.lower().endswith('phrasebook'):
            variants.append(candidate+' phrasebook')
        for variant in dict.fromkeys(variants):
            try:
                candidate_title,candidate_soup,_=parse_page(variant)
                if candidate_soup.find_all('dl') or candidate_soup.find_all('table'):
                    title,soup,page=candidate_title,candidate_soup,variant
                    break
            except Exception:
                continue
        if soup is not None:break
    if soup is None:return None,[]
    phrases=[];seen=set()
    # Phrasebook entries are definition lists below headings such as Basics,
    # Problems and Eating. Walk each list once; the previous heading-based
    # traversal skipped entries because MediaWiki places headings in wrappers.
    for dl in soup.find_all('dl'):
        heading=dl.find_previous(['h2','h3','h4'])
        category=clean(heading.get_text(' ',strip=True)) if heading else 'Travel basics'
        if norm(category) not in ('basics','problems','problem','transportation','lodging','money','eating','emergencies','authority','shopping','bars','driving'):
            continue
        for dt in dl.find_all('dt'):
            english=clean(dt.get_text(' ',strip=True))
            dd=dt.find_next_sibling('dd')
            if not dd:continue
            translated=clean(dd.get_text(' ',strip=True));key=norm(english)
            if len(english)<3 or len(english)>100 or not translated or len(translated)>260 or key in seen:continue
            # Exclude vocabulary and pronunciation tables; retain common one-word greetings.
            if len(key.split())<2 and key not in ('yes','no','hello','goodbye','thanks','please','cheers'):continue
            if not re.search(r'[A-Za-z]',english):continue
            if re.match(r'^(?:[0-9]+|one|two|three|four|five|six|seven|eight|nine|ten)\b',english,re.I):continue
            phon='';ital=dd.find('i') or dd.find('em')
            if ital:phon=clean(ital.get_text(' ',strip=True))
            if not phon:
                parens=re.findall(r'\(([^()]*)\)',translated)
                if parens:phon=parens[-1]
            translated=re.sub(r'\s*\([^()]*\)\s*$','',translated).strip()
            # Phrasebooks often append literal/gloss notes; keep the useful translation.
            translated=re.split(r'\s*(?:\(literally:|\(lit\.|:JLU:)',translated,maxsplit=1,flags=re.I)[0].strip()
            if not translated:continue
            seen.add(key)
            phrases.append({'id':'phrase_'+slug(english),'category':category,'english':english,'translated':translated,'phonetic':phon or translated,'context_tip':'Use the wording and pronunciation from the linked phrasebook; regional usage may vary.'})
            if len(phrases)>=16:return title,phrases
    return title,phrases[:16]

def country_metadata(name,rest):
    key=norm(name)
    aliases={'cote d ivoire':['cote d ivoire','ivory coast'],'cabo verde':['cabo verde','cape verde'],'congo':['republic of the congo','congo'],'democratic republic of the congo':['democratic republic of the congo'],'brunei':['brunei darussalam','brunei'],'eswatini':['eswatini','swaziland'],'bahamas':['bahamas','the bahamas'],'antigua and barbuda':['antigua and barbuda']}
    targets=aliases.get(key,[key])
    for c in rest:
        if not isinstance(c,dict):
            continue
        names=[norm(c.get('name',{}).get('common','')),norm(c.get('name',{}).get('official',''))]+[norm(x) for x in c.get('altSpellings',[])]
        if any(t and any(t==n or t in n or n in t for n in names if n) for t in targets):return c
    return {}

def facts_from(soup,places):
    sec=section_html(soup,'Understand');out=[]
    for p in sec.select('p'):
        text=sentence(p.get_text(' ',strip=True),400)
        if len(text)>35 and not text.lower().startswith(('contents','see also')):out.append(text)
        if len(out)>=8:break
    if len(out)<4:
        out += [f"{p['name']}: {p['description']}" for p in places[:8-len(out)]]
    return [{'id':f'fact_{i+1:02d}','topic':'Country context','fact':v} for i,v in enumerate(out[:8])]

def build_country(name,rest):
    title=ALIAS.get(name,name)
    page_title,soup,_=parse_page(title)
    overview_paras=[sentence(p.get_text(' ',strip=True),900) for p in soup.select('.mw-parser-output > p') if len(clean(p.get_text(' ',strip=True)))>50]
    summary=overview_paras[0] if overview_paras else f'{name} has destinations, regional food and visitor customs described in the linked travel guide.'
    country_data=country_metadata(name,rest)
    curr=country_data.get('currencies') or {}
    if curr:
        code,detail=next(iter(curr.items()));currency={'name':detail.get('name',code),'code':code,'symbol':detail.get('symbol',code)}
    else:currency={'name':'Check local currency information','code':'','symbol':'—'}
    langs=list((country_data.get('languages') or {}).values())
    language=', '.join(langs) if langs else 'See linked country guide'
    zones=country_data.get('timezones') or []
    timezone=', '.join(zones) if zones else 'Check local time information'

    places=[]
    for section_name,kind in [('Cities','city'),('Towns','city'),('Other destinations','region')]:
        places.extend(list_destinations(section_html(soup,section_name),kind))
    if len(places)<10:
        places.extend(supplemental_destinations(soup,places))
    if len(places)<10:
        places.extend(list_destinations(section_html(soup,'See'),'see'))
    # De-duplicate by name and keep source descriptions.
    unique=[];seen=set()
    for p in places:
        k=norm(p['name'])
        if k not in seen:seen.add(k);unique.append(p)
    places=unique[:12]
    # Several small-island guide pages only describe a handful of settlements;
    # keep the real entries rather than fabricate destinations.
    landmarks=[]
    for i,p in enumerate(places):
        item={'id':slug(p['name']),'name':p['name'],'category':p['category'].title()+' in the country guide','neighborhood':name,'description':p['description'],'tips':['Check current local transport, access and opening details before setting out.'],'tags':[name,p['category'],'travel'],'source_id':'wikivoyage_country'}
        if p.get('coordinates'):item['coordinates']=p['coordinates']
        landmarks.append(item)
    foods_raw=foods_from(section_html(soup,'Eat'))
    # Empty is permitted for sparse pages; the app can still show the rest of
    # the guide without presenting made-up dishes.
    foods=[]
    for f in foods_raw[:12]:
        foods.append({'id':slug(f['name']),'name':f['name'],'category':'Local food','description':f['description'],'where_to_try':f"Look for {f['name']} at restaurants and markets in {name}; individual listings change.",'dietary_notes':'Recipe and cross-contact details vary by venue. Ask about allergens and preparation before ordering.','source_id':'wikivoyage_country'})
    lang_title,phrases=phrasebook_from(soup,language)
    # Keep the guide publishable when a community phrasebook is absent; never
    # invent translations just to fill the section.

    questions=[]
    for i,p in enumerate(landmarks[:10]):
        correct=i%4;wrong=[landmarks[(i+j)%len(landmarks)]['name'] for j in range(1,len(landmarks)) if j%4!=correct][:3]
        options=wrong[:];options.insert(correct,p['name'])
        questions.append({'id':f'{country_data.get("cca2",slug(name))}_q{i+1:02d}'.lower(),'question':f"Which destination is described this way: {p['description']}",'options':options,'correct_index':correct,'explanation':f"{p['name']}: {p['description']}"})
    facts=facts_from(soup,landmarks)
    bases=[p['name'] for p in landmarks if p['category']=='city'][:3] or [p['name'] for p in landmarks[:3]]
    source_url='https://en.wikivoyage.org/wiki/'+urllib.parse.quote(page_title.replace(' ','_'),safe='()_,')
    hist_url=source_url.replace('/wiki/','/w/index.php?title=')+'&action=history'
    sources=[{'id':'wikivoyage_country','title':f'Wikivoyage: {page_title} country guide and revision history','publisher':'Wikivoyage contributors','url':source_url,'history_url':hist_url,'license':'CC BY-SA 4.0','license_url':LICENSE,'changes_made':'Selected entries and descriptions were shortened and structured into an offline guide.','checked_on':TODAY}]
    if lang_title:
        phrase_url='https://en.wikivoyage.org/wiki/'+urllib.parse.quote(lang_title.replace(' ','_'),safe='()_,')
        sources.append({'id':'wikivoyage_phrasebook','title':f'Wikivoyage phrasebook: {lang_title}','publisher':'Wikivoyage contributors','url':phrase_url,'history_url':phrase_url.replace('/wiki/','/w/index.php?title=')+'&action=history','license':'CC BY-SA 4.0','license_url':LICENSE,'changes_made':'Selected phrasebook entries were shortened and structured for offline use.','checked_on':TODAY})
    cc2=country_data.get('cca2','').lower() or slug(name)[:2]
    package_id=f'{slug(name)}_{cc2}_v1';folder=ROOT/'shared/packages'/slug(name);folder.mkdir(parents=True,exist_ok=True)
    dos=[];donts=[]
    respect=section_html(soup,'Respect')
    for li in respect.select('li'):
        text=sentence(li.get_text(' ',strip=True),260)
        if len(text)>20:
            (dos if len(dos)<4 else donts).append(text)
        if len(dos)>=4 and len(donts)>=4:break
    pack={'manifest':{'package_id':package_id,'destination_id':slug(name),'name':name,'country':name,'region':None,'coverage_scope':'country','version':1,'schema_version':'1.0.0','created_at':TODAY+'T00:00:00Z','size_bytes':1,'checksum_sha256':'0'*64,'checksum_file':package_id+'.sqlite','capabilities':{'offline_fts':True,'offline_maps':True,'audio_phrases':False},'content_license':'CC BY-SA 4.0 for reused Wikivoyage text; see content_sources for attribution and history links.'},
    'overview':{'tagline':f'{name}: country-wide travel guide','summary':summary,'currency':{**currency,'tipping_culture':'Tipping customs vary by service and region; check the bill and ask locally.'},'language':language,'timezone':timezone,'emergency_numbers':{},'cultural_dos_and_donts':{'dos':dos or ['Follow posted guidance at cultural, religious and protected sites.','Ask permission before photographing people or private places.'],'donts':donts or ['Do not enter sacred, protected or private areas without permission.','Check current local travel and safety guidance before setting out.']}},
    'landmarks':landmarks,'foods':foods,'phrases':phrases,'quizzes':[{'id':slug(name)+'_country_quiz_v1','title':name+' Places and Phrases Quiz','difficulty':'easy','questions':questions}],
    'facts':facts,'hotels':[{'id':'base_'+slug(b),'name':'Suggested base area: '+b,'neighborhood':b,'tier':'Area suggestion, not a hotel listing','price_night':'Rates and availability vary by property; check providers directly.','description':f'{b} is one of the guide-listed cities to consider as a base. Compare location, transport and current reviews.','tips':'Verify current prices and availability with the property or booking provider.'} for b in bases],
    'airports':[],'content_sources':sources}
    source=folder/(package_id+'.json');source.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    db=folder/(package_id+'.sqlite');compile_package_to_sqlite(source,db)
    pack['manifest']['size_bytes']=db.stat().st_size;pack['manifest']['checksum_sha256']=hashlib.sha256(db.read_bytes()).hexdigest()
    source.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    return {'country':name,'package_id':package_id,'page':page_title,'places':len(landmarks),'foods':len(foods),'phrases':len(phrases),'quiz':len(questions),'phrasebook':lang_title}

def main():
    index=json.loads((ROOT/'shared/packages/index.json').read_text(encoding='utf-8'))
    covered={x.get('country') for x in index['packages'] if x.get('coverage_scope')=='country'}
    catalog=json.loads((ROOT/'shared/destination-catalog.json').read_text(encoding='utf-8'))['countries']
    target_count=len(catalog)
    batch=[x for x in catalog if x not in covered][:target_count-len(covered)]
    # Keep guide generation independent of metadata services that now require
    # credentials. Wikivoyage itself is the content source; unknown metadata is
    # explicitly labelled so the app does not present guessed values as facts.
    rest=[]
    good=[];fail=[];completed=0
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures={pool.submit(build_country,name,rest):name for name in batch}
        for future in as_completed(futures):
            name=futures[future];completed+=1
            try:
                result=future.result();good.append(result)
                print(f"[{completed}/{len(batch)}] {name}: {result['places']} places, {result['foods']} foods, {result['phrases']} phrases, {result['quiz']} quiz Qs ({result['phrasebook']})",flush=True)
            except Exception as exc:
                fail.append((name,str(exc)))
                print(f"[{completed}/{len(batch)}] SKIP {name}: {exc}",flush=True)
    report={'generated_on':TODAY,'successes':good,'failures':[{'country':n,'reason':e} for n,e in fail]}
    (ROOT/'backend'/'scripts'/'country_batch_to_195_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(f"\nCreated {len(good)}/{len(batch)} country guides; {len(fail)} need follow-up.")

if __name__=='__main__':main()
