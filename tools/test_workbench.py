from pathlib import Path
import json, tempfile, unittest, zipfile
import workbench as wb
def bundle(path,version,payload,legacy=None,extra=False):
    m={"version":version,"schema_version":1,"files":{k:wb.digest(v) for k,v in payload.items()},"legacy":legacy or {}}
    with zipfile.ZipFile(path,"w") as z:
        z.writestr(wb.RELEASE,wb.jsonbytes(m))
        for k,v in payload.items():z.writestr(k,v)
        if extra:z.writestr("../escape.md",b"bad")
class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name).resolve()/"vault"; self.root.mkdir()
    def tearDown(self):self.tmp.cleanup()
    def test_init_no_account_idempotent_and_existing_sync(self):
        r=self.root
        old=r/"Knowledge";old.mkdir();(old/"personal.md").write_text("personal note")
        preview=wb.init(r,"icloud");self.assertFalse((r/wb.STATE).exists());self.assertIn("Knowledge/Seed",preview["create_dirs"])
        wb.init(r,"icloud",True);state=(r/wb.STATE/"config.json");before=state.read_bytes();mt=state.stat().st_mtime_ns
        wb.init(r,"git",True);self.assertEqual(state.read_bytes(),before);self.assertEqual(state.stat().st_mtime_ns,mt);self.assertEqual((old/"personal.md").read_text(),"personal note")
        self.assertEqual(wb.doctor(r)["sync"],"icloud")
    def test_capture_promote_search_scope(self):
        r=self.root;wb.init(r,"local",True)
        (r/"Private").mkdir();(r/"Private"/"secret.md").write_text("sample needle")
        raw=wb.capture(r,"Input","https://example.invalid/guide","sample needle",True);orig=(r/raw).read_bytes()
        self.assertEqual(wb.search(r,["needle"]),[])
        self.assertEqual(len(wb.search(r,["needle"],True)),1)
        d=wb.inbox(r)[0]["digest"];self.assertEqual(wb.inbox(r)[0]["state"],"pending")
        seed=wb.promote(r,raw,d,"Key idea","A reusable needle example.")
        self.assertEqual((r/raw).read_bytes(),orig);self.assertEqual(wb.inbox(r)[0]["state"],"processed")
        self.assertEqual(wb.search(r,["needle"])[0]["path"],seed)
        with self.assertRaises(ValueError):wb.promote(r,raw,d,"Repeated","dup")
        with self.assertRaises(ValueError):wb.capture(r,"Dup","https://example.invalid/guide","dup")
    def test_opt_in_and_digest_guard(self):
        r=self.root;wb.init(r,"local",True)
        a=wb.capture(r,"Raw","https://example.invalid/raw","data",False);self.assertEqual(wb.inbox(r),[])
        b=wb.capture(r,"Eligible","https://example.invalid/eligible","data",True);h=wb.inbox(r)[0]["digest"]
        with (r/b).open("a") as f:f.write("changed")
        with self.assertRaises(ValueError):wb.promote(r,b,h,"New","summary")
        self.assertFalse((r/"Knowledge/Seed/New.md").exists())
    def test_existing_v1_upgrade_no_git(self):
        r=self.root;(r/"Home.md").write_bytes(b"V1 dashboard");(r/"README.md").write_bytes(b"custom docs")
        (r/"Knowledge").mkdir();(r/"Knowledge"/"personal.md").write_bytes(b"personal")
        wb.init(r,"existing",True);config=(r/wb.STATE/"config.json").read_bytes()
        z=Path(self.tmp.name)/"upgrade.zip";payload={"Home.md":b"V2 dashboard","README.md":b"new docs","AGENTS.md":b"new instructions"}
        bundle(z,"2.0.0",payload,{"Home.md":wb.digest(b"V1 dashboard"),"README.md":wb.digest(b"V1 README")})
        prev=wb.upgrade(r,z);self.assertEqual(prev["files"],{"Home.md":"update","README.md":"conflict","AGENTS.md":"new"});self.assertFalse((r/"AGENTS.md").exists())
        wb.upgrade(r,z,True);self.assertEqual((r/"Home.md").read_bytes(),b"V2 dashboard");self.assertEqual((r/"README.md").read_bytes(),b"custom docs");self.assertEqual((r/"Knowledge"/"personal.md").read_bytes(),b"personal");self.assertEqual((r/wb.STATE/"config.json").read_bytes(),config)
        marker=json.loads((r/wb.STATE/"installed.json").read_text());self.assertEqual(marker["pending_version"],"2.0.0")
        self.assertEqual(wb.upgrade(r,z)["files"]["Home.md"],"current")
    def test_template_upgrade_and_repeat(self):
        r=self.root;payload={"AGENTS.md":b"v2","Home.md":b"custom-base"}
        for p,v in payload.items():(r/p).write_bytes(v)
        (r/wb.RELEASE).write_bytes(wb.jsonbytes({"version":"2.0.0","schema_version":1,"files":{k:wb.digest(v) for k,v in payload.items()}}))
        wb.init(r,"local",True);(r/"Home.md").write_bytes(b"user customized")
        z=Path(self.tmp.name)/"two.zip";bundle(z,"2.1.0",{"AGENTS.md":b"v2.1","Home.md":b"new dashboard"})
        report=wb.upgrade(r,z,True);self.assertEqual(report["files"]["Home.md"],"conflict");self.assertEqual((r/"Home.md").read_bytes(),b"user customized");self.assertEqual((r/"AGENTS.md").read_bytes(),b"v2.1")
        before=(r/"AGENTS.md").stat().st_mtime_ns;wb.upgrade(r,z,True);self.assertEqual((r/"AGENTS.md").stat().st_mtime_ns,before)
    def test_reject_unmanaged_paths_and_zip_escape(self):
        r=self.root;z=Path(self.tmp.name)/"bad.zip";bundle(z,"2.0.0",{"Knowledge/private.md":b"bad"})
        with self.assertRaises(ValueError):wb.upgrade(r,z,True)
        bundle(z,"2.0.0",{"AGENTS.md":b"ok"},extra=True)
        with self.assertRaises(ValueError):wb.upgrade(r,z,True)
        self.assertFalse((r/"AGENTS.md").exists());self.assertFalse((r.parent/"escape.md").exists())
    def test_symlink_and_downgrade(self):
        r=self.root;outside=Path(self.tmp.name)/"outside.md";outside.write_text("untouched")
        try:(r/"AGENTS.md").symlink_to(outside)
        except OSError:self.skipTest("symlink unavailable")
        z=Path(self.tmp.name)/"v2.zip";bundle(z,"2.0.0",{"AGENTS.md":b"ok"})
        with self.assertRaises(ValueError):wb.upgrade(r,z,True)
        self.assertEqual(outside.read_text(),"untouched");(r/"AGENTS.md").unlink();wb.upgrade(r,z,True)
        bundle(z,"1.0.0",{"AGENTS.md":b"old"})
        with self.assertRaises(ValueError):wb.upgrade(r,z,True)
    def test_hash_validation(self):
        r=self.root;z=Path(self.tmp.name)/"hash.zip"
        with zipfile.ZipFile(z,"w") as f:
            f.writestr(wb.RELEASE,wb.jsonbytes({"version":"2.0.0","schema_version":1,"files":{"AGENTS.md":"0"*64}}))
            f.writestr("AGENTS.md",b"fake")
        with self.assertRaises(ValueError):wb.upgrade(r,z,True)
        self.assertFalse((r/"AGENTS.md").exists())
    def test_no_overwrite_capture(self):
        r=self.root;wb.init(r,"local",True);wb.capture(r,"Same","first","body")
        with self.assertRaises(FileExistsError):wb.capture(r,"Same","second","different")
        self.assertIn("body",(r/"Inbox/Same.md").read_text())
if __name__=="__main__":unittest.main()
