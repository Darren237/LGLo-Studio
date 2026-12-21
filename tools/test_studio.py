"""Integration tests against the real native compiler and interactive pipe."""
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import live
import studio
from compile import compile_file, frontend
from build import BUILD, EXE


def program(body):
    return "debut " + body + " fin"


class StudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        frontend()

    def run_live(self, body, values=(), cancel=False, **options):
        messages = []
        inputs = iter(values)
        key = None

        def emit(msg):
            nonlocal key
            messages.append(msg)
            if "session" in msg:
                key = msg["session"]
            if msg.get("waiting"):
                if cancel:
                    live.control({"session":key,"stop":True})
                elif (value:=next(inputs,None)) is not None:
                    live.control({"session":key,"value":value})

        with tempfile.TemporaryDirectory(dir=BUILD) as d:
            source = Path(d)/"case.lglo"
            source.write_text(program(body),encoding="utf8")
            exe = compile_file(source,Path(d)/EXE)
            result = live.execute(exe,emit,**options)
        self.assertNotIn(key,live.sessions)
        output = "".join(p.get("append","") for p in messages+[result]).replace("\r","")
        return result,output

    def test_two_reads(self):
        res,out = self.run_live("var a,b:entier; lire(a); ecrire(a); lire(b); ecrire(a+b);",["8","13"])
        self.assertEqual((res["exit"],out),(0,"8\n21\n"))

    def test_same_clock_tick(self):
        # The prompt and session start can share a clock tick on Windows.
        import time
        clock = time.monotonic
        start = clock()
        def coarse_clock():
            now = clock()
            return start if now - start < 10 else now
        with patch.object(live, "time") as timer:
            timer.monotonic.side_effect = coarse_clock
            res,out = self.run_live("var x:entier; lire(x); ecrire(x);",["17"],idle=1)
        self.assertEqual((res["exit"],out),(0,"17\n"))

    def test_invalid_input(self):
        res,out = self.run_live("var a:entier; lire(a); ecrire(a);",["abc"])
        self.assertNotEqual(res["exit"],0)
        self.assertIn("entier attendu",out)

    def test_idle(self):
        res,_ = self.run_live("var a:entier; lire(a); ecrire(a);",idle=.2)
        self.assertIn("saisie",res["error"])

    def test_stop(self):
        res,_ = self.run_live("var a:entier; lire(a); ecrire(a);",cancel=True)
        self.assertIn("Arrêt",res["error"])

    def test_time(self):
        res,_ = self.run_live("var a:entier; a <-- 0; tantque vrai faire a <-- 1; fin_tantque ecrire(a);",seconds=.35)
        self.assertIn("Durée",res["error"])

    def test_output(self):
        res,out = self.run_live("tantque vrai faire ecrire(123456); fin_tantque")
        self.assertIn("128 Kio",res["error"])
        self.assertLessEqual(len(out),live.LIMIT)

    def test_limits(self):
        for source,value in [("a"*131073,""),("é"*65537,""),("","1"*32769)]:
            with self.assertRaises(ValueError):
                studio.process(dict(source=source,input=value,action="analyse"))

    def test_rejected(self):
        with self.assertRaises(ValueError):
            live.control({"session":"missing","value":"8"})
        with self.assertRaises(ValueError):
            studio.process(dict(action="invalid",source=""))
        res=studio.process(dict(action="run",source=program("ecrire(missing);")))
        self.assertTrue(res["error"])
        self.assertNotIn("exe",res)


if __name__=="__main__":
    unittest.main(verbosity=2)
