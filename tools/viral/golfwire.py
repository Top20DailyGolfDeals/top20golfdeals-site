import sys,json,re,html,subprocess,urllib.parse as u
def get(p): 
    r=subprocess.run(['curl','-sL','--compressed','-m','40','-A','Mozilla/5.0','https://thegolfwire.com/wp-json/wp/v2/'+p],capture_output=True,text=True).stdout
    try: return json.loads(r)
    except Exception: return []
strip=lambda s:html.unescape(re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',s)))
if sys.argv[1]=='m':
  for q in sys.argv[2:]:
    print('==',q)
    for m in get('media?per_page=40&search='+u.quote(q)):
      if isinstance(m,dict): d=m.get('media_details',{}); print(m['date'][:10],d.get('width'),d.get('height'),m['source_url'].split('uploads/')[-1])
elif sys.argv[1]=='s':
  for q in sys.argv[2:]:
    print('==',q)
    for m in get('posts?per_page=12&after=2024-06-01T00:00:00&search='+u.quote(q)): print(m['date'][:10],m['slug'],'|',strip(m['title']['rendered'])[:90])
else:
  for q in sys.argv[2:]:
    for m in get('posts?slug='+q):
      print('==',m['date'][:10],m['link'],strip(m['title']['rendered'])); print(strip(m['content']['rendered'])[:7000]); print(sorted(set(re.findall(r'uploads/([^"\s]+?\.(?:jpe?g|png|webp))',m['content']['rendered']))-{None})[:30])
