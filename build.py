import json,re,sys
old=open('index.html').read() if len(sys.argv)<2 else open(sys.argv[1]).read()
S=re.search(r'const S=(\[\[.*?\]\]);',old,re.S).group(1)
L=re.search(r'const L=(\[\[.*?\]\]);',old,re.S).group(1)
src=open('index.src.html').read()
src=src.replace('__STARS__',S).replace('__LINES__',L).replace('__QRS__',open('/tmp/qrs.json').read()).replace('__GALLERY__',json.dumps(json.load(open('/tmp/gal.json'))))
open('index.new.html','w').write(src)
print('ok',len(src))
