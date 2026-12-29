#!/usr/bin/env python3
"""AI-first vault operations. Standard library; no network, Git, Obsidian or credentials required."""
from __future__ import annotations

import argparse, datetime as dt, hashlib, json, os, re, shutil, sys, zipfile, unicodedata
from pathlib import Path, PurePosixPath
from tempfile import NamedTemporaryFile

STATE = ".workbench"
RELEASE = "workbench-release.json"
SYNC = ("local", "existing", "git", "obsidian-sync", "icloud", "other")
DIRS = ("Inbox", "Knowledge/Seed", "Knowledge/Growing", "Knowledge/Evergreen", "Knowledge/Archive", "Reading Candidates", "Resources")
MAX_NOTE = 256 * 1024
MAX_BUNDLE = 20 * 1024 * 1024
SCHEMA = 1
CORE_FILES = {"AGENTS.md","README.md","Home.md","LICENSE","工作台使用指南.md","CHANGELOG.md","模板/知识笔记.md",".obsidian/snippets/knowledge-system.css","tools/workbench.py","tools/build_release.py","tools/test_workbench.py","tools/git_sync.py","tools/test_git_sync.py","tools/install-obsidian-plugins.py","third_party/NOTICE.md"}
def digest(b): return hashlib.sha256(b).hexdigest()
def today(): return dt.date.today().isoformat()
def checked(root, rel):
    p = PurePosixPath(rel)
    if p.is_absolute() or not p.parts or p.as_posix() != rel or "\\" in rel or any(i in ("", ".", "..") for i in p.parts):
        raise ValueError("invalid relative path")
    obj=root
    for part in p.parts:
        obj=obj/part
        if obj.is_symlink(): raise ValueError("symlink refused: "+rel)
    if not obj.resolve().is_relative_to(root.resolve()):
        raise ValueError("path outside vault")
    return obj
def write_new(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f: f.write(data)
def replace_checked(path, data, expected):
    # Never replace a locally customized file.
    if path.is_symlink() or not path.is_file() or digest(path.read_bytes()) != expected:
        raise ValueError("file changed since preview: "+path.name)
    with NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data); temp=Path(f.name)
    try:
        if path.is_symlink() or digest(path.read_bytes())!=expected:
            raise ValueError("file changed during update")
        os.replace(temp,path)
    finally:
        if temp.exists(): temp.unlink()
def jsonbytes(data):
    return (json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode()
def load_json(path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default
def save_state(root, name, value):
    p=checked(root,STATE+"/"+name); data=jsonbytes(value)
    if p.exists():
        if p.read_bytes()==data: return
        replace_checked(p,data,digest(p.read_bytes()))
    else: write_new(p,data)
def managed(rel):
    p=PurePosixPath(rel)
    if p.as_posix()!=rel or p.is_absolute() or "\\" in rel or any(x in (".","..","") for x in p.parts): return False
    if rel in CORE_FILES: return True
    return (rel.startswith(".agents/skills/") and p.suffix==".md"
            or rel.startswith("docs/") and p.suffix==".md"
            or rel.startswith("third_party/licenses/") and p.suffix in (".txt",".md"))
def manifest(raw):
    m=json.loads(raw)
    if not re.fullmatch(r"\d+\.\d+\.\d+",str(m.get("version",""))) or m.get("schema_version")!=SCHEMA:
        raise ValueError("unsupported release/schema version")
    f=m.get("files")
    if not isinstance(f,dict) or not f or not all(managed(k) and re.fullmatch(r"[0-9a-f]{64}",str(v)) for k,v in f.items()):
        raise ValueError("invalid managed file manifest")
    legacy=m.get("legacy",{})
    if not isinstance(legacy,dict) or not all(managed(k) and re.fullmatch(r"[0-9a-f]{64}",str(v)) for k,v in legacy.items()):
        raise ValueError("invalid legacy baseline")
    return m
def init(root, sync="local", apply=False):
    root=root.resolve()
    if not root.is_dir(): raise ValueError("open/create a target folder first")
    config=load_json(checked(root,STATE+"/config.json"))
    marker=load_json(checked(root,STATE+"/installed.json"))
    existing=[r for r in DIRS if checked(root,r).exists()]
    missing=[r for r in DIRS if not checked(root,r).exists()]
    if any(not checked(root,r).is_dir() for r in existing): raise ValueError("folder path occupied by file")
    mpath=checked(root,RELEASE); m=manifest(mpath.read_bytes()) if mpath.exists() else None
    report={"action":"initialize","apply":apply,"existing_dirs":existing,"create_dirs":missing,"sync":config.get("sync_provider") if config else sync,"existing_config_preserved":config is not None,"baseline_present":bool(marker),"release_manifest_present":bool(m)}
    if not apply: return report
    for rel in missing: checked(root,rel).mkdir(parents=True,exist_ok=True)
    if config is None:
        save_state(root,"config.json",{"schema_version":SCHEMA,"sync_provider":sync,"automatic_capture":False,"automatic_push":False,"desktop_enhancements":False})
    if marker is None and m:
        verified={rel:h for rel,h in m["files"].items() if checked(root,rel).is_file() and digest(checked(root,rel).read_bytes())==h}
        save_state(root,"installed.json",{"version":m["version"],"schema_version":SCHEMA,"files":verified})
    return report
def version_tuple(v): return tuple(map(int,v.split(".")))
def upgrade(root, bundle, apply=False):
    root=root.resolve(); marker=load_json(checked(root,STATE+"/installed.json"),{"files":{},"schema_version":SCHEMA,"version":"0.0.0"})
    if marker.get("schema_version")!=SCHEMA: raise ValueError("schema migration requires separate review")
    with zipfile.ZipFile(bundle) as z:
        if len(z.infolist())>500 or sum(i.file_size for i in z.infolist())>MAX_BUNDLE:
            raise ValueError("bundle too large")
        names=[i.filename for i in z.infolist()]
        if len(names)!=len({unicodedata.normalize("NFC",n).casefold() for n in names}): raise ValueError("duplicate or case-colliding bundle members")
        m=manifest(z.read(RELEASE))
        if version_tuple(m["version"])<version_tuple(marker["version"]): raise ValueError("downgrade refused")
        if set(names)!=set(m["files"])|{RELEASE}: raise ValueError("unexpected/missing bundle members")
        payload={}
        for rel,h in m["files"].items():
            info=z.getinfo(rel)
            if info.is_dir() or ((info.external_attr>>16)&0o170000)==0o120000: raise ValueError("nonregular member")
            b=z.read(rel)
            if digest(b)!=h: raise ValueError("bundle integrity mismatch")
            payload[rel]=b
        classify={}; checked_hashes={}
        for rel,h in m["files"].items():
            p=checked(root,rel)
            if not p.exists(): classify[rel]="new"
            elif not p.is_file(): classify[rel]="conflict"
            else:
                actual=digest(p.read_bytes()); checked_hashes[rel]=actual
                if actual==h: classify[rel]="current"
                elif actual==marker.get("files",{}).get(rel) or (not marker.get("files",{}).get(rel) and actual==m.get("legacy",{}).get(rel)): classify[rel]="update"
                else: classify[rel]="conflict"
        report={"version":m["version"],"apply":apply,"files":classify,"retired_preserved":sorted(set(marker.get("files",{}))-set(m["files"]))}
        if not apply: return report
        # Confirm integrity and all eligible destination files before any write.
        for rel,action in classify.items():
            p=checked(root,rel)
            if action=="new" and p.exists(): raise ValueError("file appeared after preview")
            if action in ("update","current") and (not p.is_file() or digest(p.read_bytes())!=checked_hashes[rel]): raise ValueError("file changed after preview")
        newbase=dict(marker.get("files",{}))
        for rel,action in classify.items():
            p=checked(root,rel)
            if action=="new": write_new(p,payload[rel])
            elif action=="update": replace_checked(p,payload[rel],checked_hashes[rel])
            if action!="conflict": newbase[rel]=m["files"][rel]
        conflicts=any(a=="conflict" for a in classify.values())
        state={"schema_version":SCHEMA,"version":marker["version"] if conflicts else m["version"],"files":newbase}
        if conflicts: state["pending_version"]=m["version"]
        save_state(root,"installed.json",state)
        # Keep installer manifest; it cannot override user sync settings.
        relp=checked(root,RELEASE); raw=jsonbytes(m)
        if not conflicts:
            if not relp.exists(): write_new(relp,raw)
        return report
def metadata(content):
    m=re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)",content,re.S)
    if not m: return {}
    data={}
    for line in m.group(1).splitlines():
        if re.match(r"^[a-zA-Z_][a-zA-Z0-9_-]*:",line):
            key,value=line.split(":",1); value=value.strip()
            try: data[key]=json.loads(value)
            except (ValueError,TypeError): data[key]=value
    return data
def iterate(root,include_inbox=False):
    paths=("Knowledge","Inbox") if include_inbox else ("Knowledge",)
    for name in paths:
        base=checked(root,name)
        if not base.is_dir(): continue
        for folder,dirs,files in os.walk(base,followlinks=False):
            dirs[:]=[d for d in dirs if not d.startswith(".") and d.lower() not in ("private","journal","attachments","notes") and not (Path(folder)/d).is_symlink()]
            for f in files:
                if f.startswith(".") or not f.lower().endswith(".md"): continue
                p=Path(folder)/f
                if p.is_symlink() or p.stat().st_size>MAX_NOTE: continue
                yield p
def listnotes(root,include_inbox=False):
    rows=[]
    for p in iterate(root,include_inbox):
        body=p.read_text(encoding="utf-8",errors="replace")
        m=metadata(body)
        rows.append({"path":p.relative_to(root).as_posix(),"title":str(m.get("title") or p.stem),"status":m.get("status"),"date":m.get("updated") or m.get("created") or m.get("date"),"metadata":m})
    return sorted(rows,key=lambda x:x["path"])
def search(root,terms,include_inbox=False,limit=5):
    terms=[t.strip().casefold() for t in terms if t.strip()][:5]
    if not terms: return []
    rows=[]
    for p in iterate(root,include_inbox):
        body=p.read_text(encoding="utf-8",errors="replace"); m=metadata(body)
        title=str(m.get("title") or p.stem); h=title.casefold(); b=body.casefold()
        score=sum(3*(t in h)+(t in b) for t in terms)
        if score:
            lines=[l.strip()[:300] for l in body.splitlines() if any(t in l.casefold() for t in terms)]
            rows.append({"path":p.relative_to(root).as_posix(),"title":title,"status":m.get("status"),"date":m.get("updated") or m.get("created") or m.get("date"),"snippet":next(iter(lines),"") ,"score":score})
    return sorted(rows,key=lambda x:(-x["score"],x["path"]))[:max(1,min(limit,10))]
def lint(root,include_inbox=False):
    result=[]
    for row in listnotes(root,include_inbox):
        if row["status"] not in ("inbox","seed","growing","evergreen","archive"): result.append({"path":row["path"],"issue":"missing or unusual status"})
        if not row["date"]: result.append({"path":row["path"],"issue":"missing date"})
    return result
def name(title):
    s=re.sub(r'[\\/:*?"<>|\x00-\x1f]','-',title).strip(" .")
    if not s or s in (".","..") or len(s)>100: raise ValueError("invalid note title")
    return s+".md"
def note_bytes(title,status,source,body,extra=None):
    meta={"title":title,"status":status,"created":today(),"updated":today(),"source":source}
    meta.update(extra or {})
    fm="---\n"+"\n".join(k+": "+json.dumps(v,ensure_ascii=False) for k,v in meta.items())+"\n---\n\n"
    return (fm+"# "+title+"\n\n"+body.strip()+"\n").encode()
def read_body(path):
    p=Path(path)
    if not p.is_file() or p.stat().st_size>MAX_NOTE: raise ValueError("body file missing or too large")
    return p.read_text(encoding="utf-8")
def capture(root,title,source,body,op=False):
    if not source.strip(): raise ValueError("explicit source required (record unknown honestly)")
    for row in listnotes(root,True):
        if row["metadata"].get("source")==source: raise ValueError("source already recorded: "+row["path"])
    rel="Inbox/"+name(title);p=checked(root,rel)
    write_new(p,note_bytes(title,"inbox",source,body,{"auto_maintain":op}))
    return rel
def inbox(root):
    results=[]
    known={}
    for row in listnotes(root,False):
        m=row["metadata"]
        if m.get("inbox_path"): known.setdefault(m["inbox_path"],set()).add(m.get("inbox_digest"))
    for p in iterate(root,True):
        rel=p.relative_to(root).as_posix()
        if not rel.startswith("Inbox/"): continue
        b=p.read_bytes();m=metadata(b.decode(errors="replace"))
        if m.get("status")!="inbox" or m.get("auto_maintain") is not True: continue
        h=digest(b)
        state="processed" if h in known.get(rel,set()) else "review-required" if rel in known else "pending"
        results.append({"path":rel,"digest":h,"state":state,"title":m.get("title") or p.stem})
    return results
def promote(root,src,expected,title,body,sync_approved=False):
    matches=[r for r in inbox(root) if r["path"]==src]
    if len(matches)!=1 or matches[0]["digest"]!=expected or matches[0]["state"]!="pending": raise ValueError("already processed, changed, or not explicitly eligible")
    p=checked(root,src); original=p.read_bytes()
    if digest(original)!=expected: raise ValueError("source changed")
    m=metadata(original.decode()); source=m.get("source")
    if not source: raise ValueError("source missing")
    for row in listnotes(root,False):
        if row["metadata"].get("source")==source: raise ValueError("related source already exists; review required")
    rel="Knowledge/Seed/"+name(title)
    write_new(checked(root,rel),note_bytes(title,"seed",source,body,{"inbox_path":src,"inbox_digest":expected,**({"sync_approved":True} if sync_approved else {})}))
    return rel
def doctor(root):
    return {"vault_exists":root.is_dir(),"python":sys.version.split()[0],"skills_present":len(list(checked(root,".agents/skills").glob("*/SKILL.md"))) if checked(root,".agents/skills").is_dir() else 0,"optional_commands":{c:bool(shutil.which(c)) for c in ("git","obsidian","defuddle","ob")},"release_manifest":checked(root,RELEASE).is_file(),"initialized":checked(root,STATE+"/config.json").is_file(),"sync":(load_json(checked(root,STATE+"/config.json"),{}) or {}).get("sync_provider"),"network_access":"not checked or needed","cloud_access":"not assumed"}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vault",default=".");subs=ap.add_subparsers(dest="cmd",required=True)
    subs.add_parser("doctor")
    ip=subs.add_parser("init");ip.add_argument("--sync",choices=SYNC,default="local");ip.add_argument("--apply",action="store_true")
    up=subs.add_parser("upgrade");up.add_argument("--bundle",required=True);up.add_argument("--apply",action="store_true")
    for cmd in ("list","lint","search"):
        sp=subs.add_parser(cmd);sp.add_argument("--include-inbox",action="store_true")
        if cmd=="search": sp.add_argument("terms",nargs="+");sp.add_argument("--limit",type=int,default=5)
    subs.add_parser("inbox")
    cap=subs.add_parser("capture");cap.add_argument("--title",required=True);cap.add_argument("--source",required=True);cap.add_argument("--body-file",required=True);cap.add_argument("--allow-maintain",action="store_true")
    pro=subs.add_parser("promote");pro.add_argument("--inbox",required=True);pro.add_argument("--digest",required=True);pro.add_argument("--title",required=True);pro.add_argument("--body-file",required=True);pro.add_argument("--sync-approved",action="store_true")
    a=ap.parse_args();r=Path(a.vault).expanduser().resolve()
    try:
        if not r.is_dir():raise ValueError("target vault does not exist")
        if a.cmd=="doctor":result=doctor(r)
        elif a.cmd=="init":result=init(r,a.sync,a.apply)
        elif a.cmd=="upgrade":result=upgrade(r,a.bundle,a.apply)
        elif a.cmd=="list":result=[{k:v for k,v in row.items() if k!="metadata"} for row in listnotes(r,a.include_inbox)]
        elif a.cmd=="lint":result=lint(r,a.include_inbox)
        elif a.cmd=="search":result=search(r,a.terms,a.include_inbox,a.limit)
        elif a.cmd=="inbox":result=inbox(r)
        elif a.cmd=="capture":result={"created":capture(r,a.title,a.source,read_body(a.body_file),a.allow_maintain)}
        elif a.cmd=="promote":result={"created":promote(r,a.inbox,a.digest,a.title,read_body(a.body_file),a.sync_approved)}
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0
    except (ValueError,OSError,zipfile.BadZipFile,KeyError) as e:
        print(json.dumps({"error":str(e)},ensure_ascii=False),file=sys.stderr);return 1
if __name__=="__main__": sys.exit(main())
