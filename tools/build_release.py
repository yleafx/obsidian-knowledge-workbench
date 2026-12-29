#!/usr/bin/env python3
"""Maintainer-only: produce a versioned upgrade bundle. Never publishes."""
import argparse, hashlib, json, subprocess, zipfile
from pathlib import Path
import workbench as wb
BASE = "7849b67a917e4196f7138eb2134c42e98d9521ee"
# Audited public-source file list; never sweep a user's vault or recursively bundle personal data.
BASE_FILES = ["AGENTS.md","README.md","Home.md","LICENSE","工作台使用指南.md","CHANGELOG.md","模板/知识笔记.md",
              ".obsidian/snippets/knowledge-system.css","tools/workbench.py","tools/build_release.py",
              "tools/test_workbench.py","tools/git_sync.py","tools/test_git_sync.py","tools/install-obsidian-plugins.py","third_party/NOTICE.md"]
DOCS = ["getting-started","sync","automation","upgrade","local-enhancements"]
SKILLS = ["workbench-init","workbench-upgrade","workbench-capture","workbench-organize","workbench-recall","workbench-review","workbench-maintain","obsidian-markdown","obsidian-cli","defuddle"]
LICENSES = ["dataview","heatmap-calendar","homepage","minimal-settings","style-settings","minimal-theme","obsidian-skills"]
FILES = BASE_FILES + ["docs/"+x+".md" for x in DOCS] + [".agents/skills/"+x+"/SKILL.md" for x in SKILLS] + [".agents/skills/obsidian-markdown/references/"+x+".md" for x in ("CALLOUTS","EMBEDS","PROPERTIES")] + ["third_party/licenses/"+x+".txt" for x in LICENSES]
def make_bundle(root,version,out_dir):
    root=root.resolve()
    payload={rel:wb.checked(root,rel).read_bytes() for rel in FILES}
    assert all(wb.managed(k) for k in payload)
    legacy={}
    prior=wb.load_json(wb.checked(root,wb.RELEASE),{})
    if prior.get("legacy"):legacy=prior["legacy"]
    else:
        for rel in FILES:
            result=subprocess.run(["git","-C",str(root),"show",BASE+":"+rel],capture_output=True)
            if result.returncode==0:legacy[rel]=wb.digest(result.stdout)
    if not legacy: raise SystemExit("legacy baseline missing; build from public template checkout")
    m={"version":version,"schema_version":wb.SCHEMA,"files":{k:wb.digest(v) for k,v in payload.items()},"legacy":legacy}
    raw=wb.jsonbytes(m);wb.manifest(raw);mp=wb.checked(root,wb.RELEASE)
    if mp.is_file():wb.replace_checked(mp,raw,wb.digest(mp.read_bytes()))
    else:wb.write_new(mp,raw)
    out=Path(out_dir);out.mkdir(parents=True,exist_ok=True);zp=out/("workbench-upgrade-"+version+".zip")
    with zipfile.ZipFile(zp,"w",compression=zipfile.ZIP_DEFLATED) as z:
        # Reproducible archive metadata; bytes remain deterministic for same content.
        for k,b in sorted({**payload,wb.RELEASE:raw}.items()):
            info=zipfile.ZipInfo(k,date_time=(2026,1,1,0,0,0)); info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
            z.writestr(info,b)
    (out/(zp.name+".sha256")).write_text(wb.digest(zp.read_bytes())+"  "+zp.name+"\n",encoding="utf-8")
    return zp
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--version",required=True);p.add_argument("--out",default="dist");a=p.parse_args()
    if not __import__("re").fullmatch(r"\d+\.\d+\.\d+",a.version):raise SystemExit("Use x.y.z")
    root=Path(__file__).resolve().parents[1]
    z=make_bundle(root,a.version,root/a.out)
    print("Built",z,"; no publish or git push.")
if __name__=="__main__":main()
