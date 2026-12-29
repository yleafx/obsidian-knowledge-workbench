from pathlib import Path
import shutil, subprocess, tempfile, unittest
import git_sync as gs
import workbench as wb
@unittest.skipUnless(shutil.which("git"),"Git optional")
class GitSyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name).resolve()
        self.remote=self.root/"remote.git";self.remote.mkdir()
        self.g(self.remote,"init","--bare","--initial-branch=main")
        self.writer=self.root/"writer";self.g(self.root,"clone",str(self.remote),str(self.writer));self.cfg(self.writer)
        (self.writer/"old.md").write_text("old");(self.writer/"local.md").write_text("base")
        self.g(self.writer,"add","old.md","local.md");self.g(self.writer,"commit","-m","base");self.g(self.writer,"push","origin","main")
        self.desk=self.root/"desktop";self.g(self.root,"clone",str(self.remote),str(self.desk));self.cfg(self.desk)
        self.app=gs.Sync(self.desk,str(self.remote),"main",fixture=True)
    def tearDown(self):self.tmp.cleanup()
    def g(self,root,*args):return subprocess.run(["git","-C",str(root),*args],check=True,capture_output=True,text=True).stdout.strip()
    def cfg(self,root):
        self.g(root,"config","user.name","Synthetic Test");self.g(root,"config","user.email","test@example.invalid")
    def remote_edit(self,file,text):
        (self.writer/file).write_text(text);self.g(self.writer,"add",file);self.g(self.writer,"commit","-m","remote");self.g(self.writer,"push","origin","main")
    def newnote(self,title="Eligible"):
        rel="Knowledge/Seed/"+title+".md";p=self.desk/rel;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(wb.note_bytes(title,"seed","example:synthetic","non-sensitive fixture",{"sync_approved":True}));return rel
    def test_pull_preserves_dirty_and_overlap_blocks(self):
        (self.desk/"local.md").write_text("local dirty");(self.desk/"untracked.md").write_text("untracked")
        self.remote_edit("new.md","remote new");self.assertEqual(self.app.pull()["status"],"updated")
        self.assertEqual((self.desk/"local.md").read_text(),"local dirty");self.assertEqual((self.desk/"untracked.md").read_text(),"untracked")
        self.remote_edit("old.md","remote change");(self.desk/"old.md").write_text("local change")
        with self.assertRaises(gs.Blocked):self.app.pull()
        self.assertEqual((self.desk/"old.md").read_text(),"local change")
    def test_single_push_and_reject_existing_staging(self):
        (self.desk/"local.md").write_text("personal change");p=self.newnote();self.g(self.desk,"add","local.md")
        with self.assertRaises(gs.Blocked):self.app.push_note(p)
        self.g(self.desk,"restore","--staged","local.md");r=self.app.push_note(p)
        self.assertEqual(r["status"],"pushed");self.assertEqual(self.g(self.remote,"rev-parse","main"),r["commit"])
        self.assertEqual((self.desk/"local.md").read_text(),"personal change");self.assertEqual(self.g(self.remote,"show","main:local.md"),"base")
    def test_ahead_commit_not_leaked(self):
        (self.desk/"local.md").write_text("unrelated confidential fixture")
        self.g(self.desk,"add","local.md");self.g(self.desk,"commit","-m","ahead");tip=self.g(self.remote,"rev-parse","main")
        with self.assertRaises(gs.Blocked):self.app.push_note(self.newnote())
        self.assertEqual(tip,self.g(self.remote,"rev-parse","main"))
    def test_unapproved_or_wrong_path(self):
        p=self.newnote();f=self.desk/p;f.write_text(f.read_text().replace("sync_approved: true","sync_approved: false"))
        with self.assertRaises(gs.Blocked):self.app.push_note(p)
        with self.assertRaises(gs.Blocked):self.app.push_note("local.md")
    def test_repo_url_validation(self):
        self.assertEqual(gs.github_repo("git@github.com:Owner/Test.git"),"owner/test")
        self.assertEqual(gs.github_repo("https://github.com/Owner/Test.git"),"owner/test")
        with self.assertRaises(gs.Blocked):gs.github_repo("https://token@github.com/Owner/Test.git")
if __name__=="__main__":unittest.main()
