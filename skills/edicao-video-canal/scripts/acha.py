import json,sys,re,unicodedata
W=json.load(open('palavras.json'))
def norm(s): return re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
toks=[(a,b,norm(t).strip()) for a,b,t in W]
toks=[x for x in toks if x[2]]
def find(ph,after=0):
    p=norm(ph).split()
    for i in range(len(toks)):
        if toks[i][0]<after: continue
        j=i;k=0;txt=''
        # greedy concatenate tokens to match phrase words
        joined=' '.join(t[2] for t in toks[i:i+len(p)*2])
        if joined.startswith(' '.join(p)) or joined.replace(' ','').startswith(''.join(p)):
            # find end
            acc='';e=i
            while e<len(toks) and len(acc.replace(' ',''))<len(''.join(p)):
                acc+=toks[e][2];e+=1
            return toks[i][0],toks[e-1][1]
    return None
if __name__=='__main__':
    for ph in sys.argv[1:]:
        print(ph,'->',find(ph))
