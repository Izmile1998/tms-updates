import sys,re
src=sys.argv[1];s=open(src,encoding='utf-8').read()
i=s.index('/* ---------- V927 / V937: Estimates window')
j=s.index('</script>',i)
k=s.rindex('})();',i,j)
s=s[:k]+'window.__ev=c=>eval(c);\n'+s[k:]
open('C:/Users/USER/Desktop/PCS/h/index.html','w',encoding='utf-8').write(s)
print('harness ok',len(s))
