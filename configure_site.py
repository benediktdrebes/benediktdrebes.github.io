#!/usr/bin/env python3
import os, sys, re, json, html
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
root = Path(__file__).resolve().parent
if len(sys.argv) != 2:
    raise SystemExit('Usage: python3 configure_site.py https://USERNAME.github.io/')
url = sys.argv[1].rstrip('/') + '/'
u = urlsplit(url)
if u.scheme != 'https' or not u.netloc or u.query or u.fragment or u.username:
    raise SystemExit('Use the public HTTPS homepage URL.')
path = root / 'index.html'
s = path.read_text(encoding='utf-8')
image = url + 'assets/social.jpg'
q = lambda x: html.escape(x, quote=True)
block = '\n'.join([f'<link rel="canonical" href="{q(url)}">', f'<meta property="og:url" content="{q(url)}">', f'<meta property="og:image" content="{q(image)}">', f'<meta name="twitter:image" content="{q(image)}">'])
if os.environ.get('GOOGLE_SITE_VERIFICATION'):
    block += '\n<meta name="google-site-verification" content="' + q(os.environ['GOOGLE_SITE_VERIFICATION']) + '">'
s = re.sub(r'<!-- URL META START -->.*?<!-- URL META END -->', lambda m: '<!-- URL META START -->\n'+block+'\n<!-- URL META END -->', s, flags=re.S)
def patch(m):
    data = json.loads(m.group(1))
    data.update({'@id':url+'#profile','url':url,'isPartOf':{'@id':url+'#website'}})
    person = data['mainEntity']
    person.update({'@id':url+'#benedikt-drebes','url':url,'image':url+'assets/portrait.jpg'})
    for article in data.get('hasPart',[]):
        article['contributor'] = {'@id':person['@id']}
        article.pop('author',None)
    return '<script id="profile-schema" type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+'</script>'
s = re.sub(r'<script[^>]*id="profile-schema"[^>]*>(.*?)</script>',patch,s,flags=re.S)
website = {'@context':'https://schema.org','@type':'WebSite','@id':url+'#website','url':url,'name':'Benedikt Drebes','inLanguage':'en','publisher':{'@id':url+'#benedikt-drebes'}}
s = re.sub(r'<script[^>]*id="website-schema"[^>]*>.*?</script>',lambda m:'<script id="website-schema" type="application/ld+json">'+json.dumps(website,ensure_ascii=False)+'</script>',s,flags=re.S)
path.write_text(s,encoding='utf-8')
ns='http://www.sitemaps.org/schemas/sitemap/0.9'; im='http://www.google.com/schemas/sitemap-image/1.1'
ET.register_namespace('',ns);ET.register_namespace('image',im)
urls=ET.Element('{'+ns+'}urlset'); page=ET.SubElement(urls,'{'+ns+'}url');ET.SubElement(page,'{'+ns+'}loc').text=url
for file in ('portrait.jpg','embryo.png'):
    item=ET.SubElement(page,'{'+im+'}image');ET.SubElement(item,'{'+im+'}loc').text=url+'assets/'+file
ET.indent(urls);ET.ElementTree(urls).write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)
(root/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+url+'sitemap.xml\n',encoding='utf-8')
print('Configured '+url)
