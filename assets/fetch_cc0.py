import json, urllib.request, pathlib, hashlib
root=pathlib.Path("cc0");root.mkdir(exist_ok=True)
def get(url):
 req=urllib.request.Request(url,headers={"User-Agent":"REAL-Studio/1.0 (asset validation)"})
 with urllib.request.urlopen(req,timeout=60) as r:return r.read()
def save(url,name):
 data=get(url);p=root/name;p.write_bytes(data)
 return {"file":str(p),"url":url,"sha256":hashlib.sha256(data).hexdigest()}
records=[]
meta=json.loads(get("https://grab3d.com/api/v1/models/baggage-carousel.json"))
(root/"carousel-metadata.json").write_text(json.dumps(meta,indent=2))
def urls(v):
 if isinstance(v,dict):
  for x in v.values():yield from urls(x)
 elif isinstance(v,list):
  for x in v:yield from urls(x)
 elif isinstance(v,str) and v.startswith("https://") and v.split("?")[0].endswith(".glb"):yield v
assert meta["license"]=="CC0-1.0", "Unexpected license"
candidates=[x["url"] for x in meta["files"] if x["format"]=="glb" and x["variant"]=="full"]
assert candidates,"No GLB download URL in model metadata"
r=save(candidates[0],"carousel.glb");assert (root/"carousel.glb").read_bytes()[:4]==b"glTF";records.append(r)
files=json.loads(get("https://api.polyhaven.com/files/hangar_concrete_floor"))
(root/"polyhaven-metadata.json").write_text(json.dumps(files,indent=2))
for key,aliases in {"diff":["diff","Diffuse","diffuse","albedo","color"],"rough":["rough","Rough","roughness","Roughness"],"nor_gl":["nor_gl","Normal","normal","normal_gl"]}.items():
 actual=next((a for a in aliases if a in files),None)
 if actual is None:raise ValueError(f"Missing {key}; available maps: {list(files)}")
 entry=files[actual]["2k"]["jpg"];records.append(save(entry["url"],key+".jpg"))
(root/"manifest.json").write_text(json.dumps({"license":"CC0 per publisher pages","files":records},indent=2))
