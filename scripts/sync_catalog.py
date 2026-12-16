import json, sys, pathlib, urllib.request, zipfile, io
dest = pathlib.Path(sys.argv[1])
try:
    req = urllib.request.Request("https://api.github.com/repos/personalpro24-rgb/Radio-Russia-Updates/releases/latest", headers={"User-Agent":"Radio-Russia-iOS"})
    with urllib.request.urlopen(req, timeout=30) as r:
        release = json.load(r)
    asset = next(a for a in release["assets"] if a["name"] == "Radio-Russia.apk")
    with urllib.request.urlopen(asset["browser_download_url"], timeout=90) as r:
        apk = r.read(50 * 1024 * 1024 + 1)
    if len(apk) > 50 * 1024 * 1024:
        raise ValueError("APK exceeds size limit")
    with zipfile.ZipFile(io.BytesIO(apk)) as z:
        def load(name):
            info = z.getinfo("assets/" + name)
            if info.file_size > 10 * 1024 * 1024: raise ValueError("Catalog exceeds size limit")
            return json.loads(z.read(info))
        stations, cities = load("stations.json"), load("cities.json")
    if not isinstance(stations,list) or not stations or not all(isinstance(s,list) and len(s)==7 and all(isinstance(s[i],str) for i in [0,1,2,3,4,6]) and isinstance(s[5],(int,float)) for s in stations):
        raise ValueError("Invalid stations")
    if not isinstance(cities,list) or not all(isinstance(c,str) for c in cities):
        raise ValueError("Invalid cities")
    for name,value in [("stations.json",stations),("cities.json",cities)]:
        (dest/name).write_text(json.dumps(value,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    print("Synchronized",release["tag_name"],len(stations),"stations")
except Exception as e:
    print("Catalog sync unavailable; using repository snapshot:",e)
