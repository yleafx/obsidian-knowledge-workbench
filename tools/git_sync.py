#!/usr/bin/env python3
"""Opt-in private GitHub sync. Never runs a push from a timer."""
from __future__ import annotations
import argparse, contextlib, json, os, plistlib, re, shutil, subprocess, sys
if sys.platform == 'win32':
    import msvcrt
else:
    import fcntl
from pathlib import Path, PurePosixPath
import unicodedata
import workbench as wb

class Blocked(Exception): pass
def github_repo(url):
    m=re.fullmatch(r"(?:git@github\.com:|https://github\.com/|ssh://git@github\.com/)([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?",url)
    if not m: raise Blocked("Expected credential-free GitHub origin URL.")
    return m.group(1).lower()
def safe_branch(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9/_-]*",name):raise Blocked("Invalid branch name.")
    return name
def env():
    x=dict(os.environ,GIT_TERMINAL_PROMPT="0",SSH_ASKPASS_REQUIRE="never",GIT_SSH_COMMAND="ssh -o BatchMode=yes")
    return x
class Sync:
    def __init__(self,root,expected,branch,gitbin=None,fixture=False):
        self.root=Path(root).resolve();self.expected=expected;self.branch=safe_branch(branch);self.gitbin=gitbin or shutil.which("git");self.fixture=fixture
        if not self.gitbin:raise Blocked("Git unavailable.")
    def git(self,*args,ok=(0,)):
        p=subprocess.run([self.gitbin,"-C",str(self.root),*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90,env=env())
        if p.returncode not in ok:raise Blocked("Git "+args[0]+" failed; no automatic retry or conflict resolution.")
        return p
    def out(self,*args):return self.git(*args).stdout.decode().strip()
    def paths(self,*args):return [os.fsdecode(s) for s in self.git(*args).stdout.split(b"\0") if s]
    def ancestor(self,a,b):return self.git("merge-base","--is-ancestor",a,b,ok=(0,1)).returncode==0
    def guard(self):
        if Path(self.out("rev-parse","--show-toplevel")).resolve()!=self.root:raise Blocked("Wrong checkout.")
        if self.out("branch","--show-current")!=self.branch:raise Blocked("Unexpected branch.")
        for args in (("remote","get-url","--all","origin"),("remote","get-url","--push","--all","origin")):
            urls=self.out(*args).splitlines()
            if len(urls)!=1 or (urls[0] if self.fixture else github_repo(urls[0]))!=self.expected:raise Blocked("Unexpected origin.")
        gd=Path(self.out("rev-parse","--absolute-git-dir"))
        if gd.resolve()!=(self.root/".git").resolve():raise Blocked("Linked worktrees are not supported.")
        if any((gd/f).exists() for f in ("index.lock","MERGE_HEAD","CHERRY_PICK_HEAD","REVERT_HEAD","rebase-merge","rebase-apply","sequencer","BISECT_LOG")):raise Blocked("Git operation in progress.")
        if self.git("diff","--cached","--quiet",ok=(0,1)).returncode:raise Blocked("Existing staged files; no sync.")
        return self.out("rev-parse","HEAD")
    def fetch(self):
        head=self.guard();tracking="refs/remotes/origin/"+self.branch
        prev=self.out("rev-parse",tracking)
        self.git("fetch","--no-tags","--no-recurse-submodules","origin","refs/heads/"+self.branch+":"+tracking)
        tip=self.out("rev-parse",tracking)
        if not self.ancestor(prev,tip):raise Blocked("Remote history rewritten.")
        if self.guard()!=head:raise Blocked("HEAD changed during fetch.")
        return head,tip
    def pull(self):
        h,tip=self.fetch()
        if h==tip:return {"status":"up_to_date","commit":h}
        if not self.ancestor(h,tip):raise Blocked("Local history ahead or divergent; no sync.")
        incoming=self.paths("diff","--name-only","--no-renames","-z",h,tip)
        dirty=self.paths("diff","--name-only","--no-renames","-z")
        dirty+=self.paths("ls-files","--others","--exclude-standard","-z")
        dirty+=self.paths("ls-files","--others","--ignored","--exclude-standard","-z")
        def norm(s):return unicodedata.normalize("NFC",s).casefold()
        def overlap(a,b):
            a,b=norm(a),norm(b);return a==b or a.startswith(b+"/") or b.startswith(a+"/")
        if any(overlap(a,b) for a in incoming for b in dirty):raise Blocked("Overlapping local edits.")
        if self.guard()!=h:raise Blocked("Checkout changed before merge.")
        self.git("merge","--ff-only","--no-autostash","--no-overwrite-ignore",tip)
        if self.out("rev-parse","HEAD")!=tip:raise Blocked("Fast-forward not verified.")
        return {"status":"updated","commit":tip}
    def reviewed(self,rel):
        parts=PurePosixPath(rel).parts
        if tuple(parts[:2])!=("Knowledge","Seed") or len(parts)<3 or not rel.endswith(".md") or any(x.startswith(".") for x in parts):raise Blocked("Only newly created Knowledge/Seed Markdown notes are eligible.")
        p=wb.checked(self.root,rel)
        if not p.is_file() or p.stat().st_size>65536:raise Blocked("Note missing or too large.")
        b=p.read_bytes();m=wb.metadata(b.decode())
        if m.get("status")!="seed" or m.get("sync_approved") is not True or not m.get("source") or not m.get("created"):raise Blocked("Missing reviewed seed metadata.")
        if rel not in self.paths("ls-files","--others","--exclude-standard","-z"):raise Blocked("Only new untracked non-ignored files allowed.")
        if re.search(r"(?i)-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:api[_-]?key|access[_-]?token|password|secret)\s*[:=]\s*['\"]?[a-z0-9_-]{12,}|sk-[a-zA-Z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}",b.decode()):raise Blocked("Potential secret; manual review needed.")
        return b
    def push_note(self,rel):
        reviewed=self.reviewed(rel);base=self.pull()["commit"]
        if self.guard()!=base or self.reviewed(rel)!=reviewed:raise Blocked("Reviewed note or HEAD changed.")
        self.git("add","--",rel)
        if self.paths("diff","--cached","--name-status","--no-renames","-z")!=["A",rel] or self.git("show",":"+rel).stdout!=reviewed:raise Blocked("Unexpected stage; no commit/push.")
        self.git("commit","-m","docs: capture reviewed knowledge note")
        new=self.out("rev-parse","HEAD")
        if self.out("rev-list","--parents","-n","1","HEAD").split()!=[new,base] or self.paths("diff-tree","--no-commit-id","--name-status","--no-renames","-r","-z","HEAD")!=["A",rel] or self.git("show","HEAD:"+rel).stdout!=reviewed:raise Blocked("Unexpected commit; no push.")
        if self.guard()!=new:raise Blocked("HEAD changed before push.")
        self.git("push","--no-follow-tags","origin",new+":refs/heads/"+self.branch)
        if self.out("ls-remote","origin","refs/heads/"+self.branch).split()[0]!=new:raise Blocked("Remote write not verified; manually inspect.")
        return {"status":"pushed","commit":new,"path":rel}
def configuration(root,repo,branch,apply):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo):raise Blocked("Require owner/repo.")
    repo=repo.lower()
    if repo=='yleafx/obsidian-knowledge-workbench':raise Blocked('The public template is not a personal sync destination.')
    app=Sync(root,repo,safe_branch(branch));app.guard()
    cfg={"repo":repo,"branch":branch,"git":app.gitbin}
    existing=wb.load_json(wb.checked(root,".workbench/git-sync.json"))
    if existing and existing!=cfg:raise Blocked("Existing sync destination differs; manual review required.")
    if apply and not existing:wb.save_state(root,"git-sync.json",cfg)
    return {"configuration":cfg,"applied":apply}
@contextlib.contextmanager
def locked(root):
    p=wb.checked(root,".workbench/git-sync.lock");p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("a+b") as f:
        if sys.platform=="win32":
            f.seek(0,2)
            if not f.tell():f.write(b"0");f.flush()
            f.seek(0)
            try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            except OSError:raise Blocked("Another sync is active.")
        else:
            try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:raise Blocked("Another sync is active.")
        yield
def install_mac_pull(root,apply,minutes):
    if sys.platform!="darwin":raise Blocked("Use this pull command in your own OS scheduler; automatic installation currently Mac only.")
    if not 1<=minutes<=1440:raise Blocked("Invalid interval.")
    id=wb.digest(str(root).encode())[:12];label="local.ai-workbench.pull."+id
    dest=Path.home()/"Library/Application Support/AI Knowledge Workbench"/id
    plist=Path.home()/"Library/LaunchAgents"/(label+".plist")
    args=[sys.executable,"-B",str(dest/"git_sync.py"),"--vault",str(root),"pull"]
    result={"label":label,"interval_seconds":minutes*60,"apply":apply,"command":args,"plist":str(plist)}
    if not apply:return result
    if dest.exists() or plist.exists():raise Blocked("Existing timer files; do not overwrite.")
    dest.mkdir(parents=True,mode=0o700);plist.parent.mkdir(parents=True,exist_ok=True)
    for f in ("git_sync.py","workbench.py"):shutil.copyfile(Path(__file__).resolve().parent/f,dest/f)
    with plist.open("xb") as fp:plistlib.dump({"Label":label,"ProgramArguments":args,"WorkingDirectory":str(dest),"RunAtLoad":True,"StartInterval":minutes*60,"ProcessType":"Background","StandardOutPath":str(dest/"pull.log"),"StandardErrorPath":str(dest/"error.log")},fp)
    p=subprocess.run(["/bin/launchctl","bootstrap","gui/"+str(os.getuid()),str(plist)],capture_output=True)
    if p.returncode:raise Blocked("Timer files created, but loading failed. Inspect before retry.")
    result["loaded"]=True
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--vault",default=".");sub=p.add_subparsers(dest="mode",required=True)
    c=sub.add_parser("configure");c.add_argument("--repo",required=True);c.add_argument("--branch",default="main");c.add_argument("--verified-private",action="store_true",required=True);c.add_argument("--apply",action="store_true")
    sub.add_parser("pull")
    u=sub.add_parser("push-note");u.add_argument("--path",required=True);u.add_argument("--reviewed",action="store_true",required=True);u.add_argument("--verified-private",action="store_true",required=True)
    i=sub.add_parser("install-mac-pull");i.add_argument("--minutes",default=15,type=int);i.add_argument("--apply",action="store_true")
    a=p.parse_args();root=Path(a.vault).expanduser().resolve()
    try:
        if a.mode=="configure":result=configuration(root,a.repo,a.branch,a.apply)
        else:
            cfg=wb.load_json(wb.checked(root,".workbench/git-sync.json"))
            if not cfg:raise Blocked("Configure confirmed private GitHub repository first.")
            app=Sync(root,cfg["repo"],cfg["branch"],cfg["git"])
            with locked(root):
                if a.mode=="pull":result=app.pull()
                elif a.mode=="push-note":result=app.push_note(a.path)
                else:app.guard();result=install_mac_pull(root,a.apply,a.minutes)
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0
    except (Blocked,ValueError,OSError,subprocess.TimeoutExpired,KeyError,IndexError) as e:
        print(json.dumps({"status":"blocked","reason":str(e)},ensure_ascii=False),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
