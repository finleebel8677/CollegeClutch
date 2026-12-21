import csv, io, json, os, re, urllib.request, html
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict

YEARS=range(2015,2026)
BASE="https://github.com/nflverse/nflverse-data/releases/download"
TEAMS={2015:["CAR","DEN"],2016:["NE","ATL"],2017:["PHI","NE"],2018:["LA","NE"],2019:["KC","SF"],2020:["KC","TB"],2021:["CIN","LA"],2022:["KC","PHI"],2023:["KC","SF"],2024:["PHI","KC"],2025:["SEA","NE"]}
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"CollegeClutch-data-builder"})
    with urllib.request.urlopen(req,timeout=90) as r: return r.read()
def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
def norm(s): return re.sub(r"[^a-z0-9]","",str(s or "").lower())
def pick(d,*keys):
    for k in keys:
        if k in d and d[k] not in (None,""): return str(d[k]).strip()
    return ""
def profile(pid):
    try:
        page=get("https://collegefootballdigest.com/players/p-"+pid).decode("utf-8","ignore")
        h=re.search(r"<h1[^>]*>(.*?)</h1>",page,re.I|re.S)
        name=html.unescape(re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",h.group(1))).strip()) if h else ""
        paras=[html.unescape(re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",x))).strip() for x in re.findall(r"<p[^>]*>(.*?)</p>",page,re.I|re.S)]
        college=""
        for line in paras:
            m=re.search(r"^[^,]+,\s*(.+?),\s*(?:19|20)\d{2}\s*[–-]",line)
            if m: college=m.group(1).strip(); break
        if not college:
            for line in paras:
                m=re.search(r"played .*? at ([A-Z][A-Za-z .&'-]+?)(?:\s*\(|\s*—|\s*from)",line,re.I)
                if m: college=m.group(1).strip(); break
        return (pid,name,college) if name and college else (pid,"","")
    except Exception:
        return (pid,"","")

def record(name,college,ident,team="",position=""):
    if not name or not college: return None
    return {"id":ident or norm(name),"name":name,"college":college,**({"team":team} if team else {}),**({"position":position} if position else {})}
def main():
    out={}
    # Rookie of the Year: AP offensive and defensive winners.
    rookies={
    2015:[("Todd Gurley","Georgia"),("Marcus Peters","Washington")],
    2016:[("Dak Prescott","Mississippi State"),("Joey Bosa","Ohio State")],
    2017:[("Alvin Kamara","Tennessee"),("Marshon Lattimore","Ohio State")],
    2018:[("Saquon Barkley","Penn State"),("Shaquille Leonard","South Carolina State")],
    2019:[("Kyler Murray","Oklahoma"),("Nick Bosa","Ohio State")],
    2020:[("Justin Herbert","Oregon"),("Chase Young","Ohio State")],
    2021:[("Ja'Marr Chase","LSU"),("Micah Parsons","Penn State")],
    2022:[("Garrett Wilson","Ohio State"),("Sauce Gardner","Cincinnati")],
    2023:[("C.J. Stroud","Ohio State"),("Will Anderson Jr.","Alabama")],
    2024:[("Jayden Daniels","LSU"),("Jared Verse","Florida State")],
    2025:[("Tetairoa McMillan","Arizona"),("Carson Schwesinger","UCLA")]}
    for y,ps in rookies.items(): out[f"rookie_{y}"]=[record(n,c,f"{y}-{norm(n)}") for n,c in ps]
    # Historical rosters are downloaded once and bundled locally for gameplay.
    roster_by_year={}
    for y in YEARS:
        data=get(f"{BASE}/rosters/roster_{y}.csv")
        roster_by_year[y]=rows(data); print("ROSTER SAMPLE",y,list(roster_by_year[y][0]) if roster_by_year[y] else [],"DEPTH",list(dict.fromkeys(pick(x,"depth_chart_position") for x in roster_by_year[y][:40])))
        teams=set(TEAMS[y]); sb=[]; starters=[]
        for r in roster_by_year[y]:
            name=pick(r,"full_name"); college=pick(r,"college"); team=pick(r,"team"); pos=pick(r,"position")
            p=record(name,college,f"{y}-{team}-{norm(name)}",team,pos)
            if not p: continue
            if team in teams: sb.append(p)
            # Starter pool is assembled from dedicated historical depth charts below.
        out[f"super_bowl_{y}"]=sb
        out[f"starters_{y}"]=starters
    # Official honors membership, joined to nflverse's player master for verified colleges.
    honors=rows(get("https://collegefootballdigest.com/data/nfl-honors.csv"))
    print("HONOR COUNTS", {str(y):sum(1 for h in honors if str(h.get("season","")).strip()==str(y)) for y in YEARS})
    print("HONOR VALUES",sorted(set((h.get("honor",""),h.get("selector","")) for h in honors if str(h.get("season","")).strip() in {str(y) for y in YEARS}))[:80]); print("2015 HONORS", [h for h in honors if str(h.get("season","")).strip()=="2015"][:8])
    players=rows(get(f"{BASE}/players/players.csv")); print("PLAYER MASTER SAMPLE",players[:2])
    by_id={}
    by_name={}
    for p in players:
        college=pick(p,"college_name","college")
        name=pick(p,"display_name","full_name")
        if not college or not name: continue
        for field in ("pfr_id","gsis_id","espn_id","nfl_id"):
            val=pick(p,field)
            if val: by_id[val.lower()]= (name,college,pick(p,"gsis_id") or val)
        by_name[norm(name)]=(name,college,pick(p,"gsis_id") or norm(name))
    print("2015 ID MATCHES",[(pid,by_id.get(pid)) for pid in ["482597","514134","501689"]])
    # Build first-string starters from nflverse depth-chart snapshots.
    for y in YEARS:
        raw=get(f"{BASE}/depth_charts/depth_charts_{y}.csv")
        depth_rows=rows(raw)
        if y<=2024:
            latest=max((int(pick(x,"week") or 0) for x in depth_rows if pick(x,"game_type").upper()=="REG"),default=0)
            selected_depth=[x for x in depth_rows if pick(x,"game_type").upper()=="REG" and int(pick(x,"week") or 0)==latest and pick(x,"depth_team")=="1"]
            team_key="club_code"; pos_key="position"
        else:
            latest=max((pick(x,"dt") for x in depth_rows),default="")
            selected_depth=[x for x in depth_rows if pick(x,"dt")==latest and pick(x,"pos_rank")=="1"]
            team_key="team"; pos_key="pos_abb"
        starter_pool=[]; starter_seen=set()
        for d in selected_depth:
            pid=pick(d,"gsis_id")
            person=by_id.get(pid.lower()) if pid else None
            if not person: continue
            name,college,ident=person
            p=record(name,college,f"{y}-{ident}",pick(d,team_key),pick(d,pos_key))
            if p and norm(name) not in starter_seen:
                starter_seen.add(norm(name)); starter_pool.append(p)
        out[f"starters_{y}"]=starter_pool
        print("STARTERS",y,len(starter_pool))
    missing=[]
    for y in YEARS:
        pb=[]; ap=[]; seen_pb=set(); seen_ap=set()
        for h in honors:
            if str(h.get("season","")).strip()!=str(y) or pick(h,"league").upper()!="NFL": continue
            honor=pick(h,"honor").lower(); selector=pick(h,"selector").upper()
            pid=pick(h,"player_id")
            if honor=="pro_bowl":
                key="pb"
                if pid.lower() in seen_pb: continue
                target=pb; seen_pb.add(pid.lower())
            elif honor=="all_pro_first" and selector=="AP":
                key="ap"
                if pid.lower() in seen_ap: continue
                target=ap; seen_ap.add(pid.lower())
            else: continue
            person=by_id.get(pid.lower())
            if not person:
                # Some honors rows identify players with a slightly different display-name spelling.
                candidate=by_name.get(norm(pick(h,"player_name","name")))
                person=candidate
            if not person:
                missing.append({"year":y,"player_id":pid,"honor":honor,"selector":selector})
                continue
            name,college,ident=person
            p=record(name,college,f"{y}-{ident}")
            if p: target.append(p)
        out[f"pro_bowl_{y}"]=pb
        out[f"all_pro_{y}"]=ap
    # Crosswalk legacy honors IDs through their public player profiles when needed.
    if missing:
        needs=[]
        for item in missing:
            category="pro_bowl" if item["honor"]=="pro_bowl" else "all_pro"
            key=category+"_"+str(item["year"])
            minimum=35 if category=="pro_bowl" else 18
            if len(out.get(key,[]))<minimum: needs.append(item)
        ids=sorted(set(x["player_id"] for x in needs))
        with ThreadPoolExecutor(max_workers=16) as executor:
            resolved={pid:(name,college) for pid,name,college in executor.map(profile,ids) if name and college}
        for item in needs:
            person=resolved.get(item["player_id"])
            if not person: continue
            name,profile_college=person
            # Prefer the season roster's official college field over text scraped from profile prose.
            match=next((r for r in roster_by_year[item["year"]] if norm(pick(r,"full_name"))==norm(name) and pick(r,"college")),None)
            if not match: continue
            college=pick(match,"college")
            category="pro_bowl" if item["honor"]=="pro_bowl" else "all_pro"
            out[category+"_"+str(item["year"])].append(record(name,college,str(item["year"])+"-cfbd-"+item["player_id"]))

    # Enrich every player with their latest 2026 NFL roster team and position.
    # Players not listed on a current roster remain explicitly marked as not rostered.
    current_rows=rows(get(f"{BASE}/rosters/roster_2026.csv"))
    current_by_name={}
    for r in current_rows:
        name=pick(r,"full_name")
        if not name: continue
        info={"team":pick(r,"team"),"position":pick(r,"position")}
        # Prefer active/in-season roster rows when the feed contains multiple records.
        status=pick(r,"status").lower()
        rank=0 if status in ("act","active","") else 1
        old=current_by_name.get(norm(name))
        if old is None or rank<old[0]: current_by_name[norm(name)]=(rank,info)
    career_by_name=defaultdict(list)
    position_by_name={}
    for y in sorted(roster_by_year):
        for r in roster_by_year[y]:
            name=pick(r,"full_name"); team=pick(r,"team"); pos=pick(r,"position")
            if name and team and team not in career_by_name[norm(name)]: career_by_name[norm(name)].append(team)
            if name and pos: position_by_name[norm(name)]=pos
    for r in current_rows:
        name=pick(r,"full_name"); team=pick(r,"team")
        if name and team and team not in career_by_name[norm(name)]: career_by_name[norm(name)].append(team)
    for pool in out.values():
        for p in pool:
            p["teams"]=career_by_name.get(norm(p["name"]),[])
    for pool in out.values():
        for p in pool:
            current=current_by_name.get(norm(p["name"]))
            if current:
                info=current[1]
                p["team"]=info["team"] or (p["teams"][-1] if p["teams"] else "Team history unavailable")
                p["position"]=info["position"] or position_by_name.get(norm(p["name"])) or p.get("position") or "Position unavailable"
            else:
                p["team"]=p["teams"][-1] if p["teams"] else "Team history unavailable"
                p["position"]=position_by_name.get(norm(p["name"])) or p.get("position") or "Position unavailable"

    # De-duplicate every pool and refuse to publish incomplete honors pools.
    for key,pool in out.items():
        seen=set(); clean=[]
        for p in pool:
            k=norm(p["name"])
            if k and k not in seen: seen.add(k); clean.append(p)
        out[key]=clean
    if missing:
        with open("data/honors-unmatched.json","w") as f: json.dump(missing,f,indent=2)
    required=[f"{c}_{y}" for c in ("pro_bowl","all_pro","super_bowl","starters","rookie") for y in YEARS]
    empty=[k for k in required if not out.get(k)]
    if empty: raise SystemExit("Refusing to publish empty pools: "+", ".join(empty)+"; sample honor fields="+str(list(honors[0]) if honors else [])+"; sample honor="+str(honors[:3]))
    # Catch likely data-mapping failures rather than shipping tiny/partial honors pools.
    for y in YEARS:
        if len(out[f"pro_bowl_{y}"])<35: raise SystemExit(f"Pro Bowl {y} unexpectedly small: {len(out[f'pro_bowl_{y}'])}")
        if len(out[f"all_pro_{y}"])<18: raise SystemExit(f"AP First-Team All-Pro {y} unexpectedly small: {len(out[f'all_pro_{y}'])}")
        if len(out[f"super_bowl_{y}"])<80: raise SystemExit(f"Super Bowl {y} roster unexpectedly small: {len(out[f'super_bowl_{y}'])}")
        if len(out[f"starters_{y}"])<250: raise SystemExit(f"Starters {y} unexpectedly small: {len(out[f'starters_{y}'])}")
    os.makedirs("data",exist_ok=True)
    with open("data/player-pools.json","w") as f: json.dump(out,f,indent=2,ensure_ascii=False)
    print("Built",len(required),"pools; total players:",sum(map(len,out.values())),"; unmatched honors:",len(missing))
if __name__=="__main__": main()
