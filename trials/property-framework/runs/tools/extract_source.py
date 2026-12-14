import sys, re
from bs4 import BeautifulSoup, NavigableString
html = open(sys.argv[1], 'rb').read().decode('utf-8', 'replace')
soup = BeautifulSoup(html, 'html.parser')
for t in soup(['script','style','nav','header','footer','noscript','svg']):
    t.decompose()
for br in soup.find_all('br'):
    br.replace_with(NavigableString('\n'))
main = soup.find('main') or soup.find('article') or soup.body
def clean(s):
    return [' '.join(x.split()) for x in s.split('\n') if x.strip()]
out = []
for el in main.find_all(['h1','h2','h3','h4','p','li','tr','pre']):
    if el.name == 'li' and el.find('p'): continue
    if el.name == 'p' and el.find_parent('tr'): continue
    if el.name == 'li' and el.find_parent('tr'): continue
    if el.name == 'tr':
        cells = [' '.join(c.get_text('').split()) for c in el.find_all(['th','td'])]
        out.append('| ' + ' | '.join(cells) + ' |')
        if el.find('th'): out.append('|' + '---|' * len(cells))
        continue
    lines = clean(el.get_text(''))
    if not lines: continue
    indent = el.find_parent(class_='ons-text-indent') is not None
    if indent:
        out.append('\n'.join('> ' + l + '  ' for l in lines).rstrip())
    else:
        pre = {'h1':'# ','h2':'## ','h3':'### ','h4':'#### ','li':'- '}.get(el.name,'')
        out.append(pre + ' '.join(lines))
print('\n\n'.join(out))
