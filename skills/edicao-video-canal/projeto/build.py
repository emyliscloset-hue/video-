import json
t=open("../scripts/template.html").read().replace('/*DATA*/',json.dumps(json.load(open("../timeline.json")),ensure_ascii=False))
open('index.html','w').write(t)
