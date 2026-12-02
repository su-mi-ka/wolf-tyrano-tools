# -*- coding: utf-8 -*-
import json
import os
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "wolf"))
import wolf  # noqa: E402

MAP = "\r\n".join([
    "[EVENTDATA_TEXT_OUTPUT]",
    "EVENT_ID=0",
    "EVENT_NAME=門番",
    "EVENT_X=3",
    "EVENT_Y=4",
    "WoditorEvCOMMAND_START",
    '[101][0,1]<0>()("こんにちは。<\\n>ここは村です。")',
    '[102][1,2]<0>(2)("はい","いいえ")',
    "[0][0,0]<0>()()",
    "WoditorEvCOMMAND_END",
    "WoditorEvCOMMAND_START",
    '[101][0,1]<1>()("二枚目の\\"ページ\\"")',
    "WoditorEvCOMMAND_END",
    "",
])

COMMON = "\r\n".join([
    "COMMON_ID=5",
    "COMMON_NAME=あいさつ",
    "WoditorEvCOMMAND_START",
    "[103][0,1]<0>()(\"コメントは数えない\")",
    '[101][0,1]<0>()("ようこそ")',
    "WoditorEvCOMMAND_END",
    "",
])


class SlotsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        game = pathlib.Path(self.tmp.name)
        (game / "Data_AutoTXT" / "MapData").mkdir(parents=True)
        (game / "Data_AutoTXT" / "BasicData").mkdir(parents=True)
        (game / "Data_AutoTXT" / "MapData" / "Town.mps.Auto.txt").write_bytes(MAP.encode("utf-8"))
        (game / "Data_AutoTXT" / "BasicData" / "CommonEvent.dat.Auto.txt").write_bytes(COMMON.encode("utf-8"))
        self.game = str(game)

    def tearDown(self):
        self.tmp.cleanup()

    def test_map_and_common_slots(self):
        got = wolf.slots(self.game)
        self.assertEqual([s["id"] for s in got],
                         ["map:Town:ev0:p0:c1", "map:Town:ev0:p0:c2", "map:Town:ev0:p1:c1", "common:5:c2"])
        first = got[0]
        self.assertEqual(first["kind"], "文章")
        self.assertEqual(first["text"], ["こんにちは。<\\n>ここは村です。"])
        self.assertEqual((first["event"], first["event_name"], first["x"], first["y"], first["page"]), (0, "門番", 3, 4, 0))
        self.assertEqual(first["line"], 7)
        self.assertEqual(got[1]["kind"], "選択肢")
        self.assertEqual(got[1]["text"], ["はい", "いいえ"])
        self.assertEqual(got[2]["indent"], 1)
        self.assertEqual(got[2]["text"], ['二枚目の\\"ページ\\"'])
        self.assertEqual(got[3]["common_name"], "あいさつ")
        self.assertEqual(got[3]["text"], ["ようこそ"])

    def test_slots_command_writes_json(self):
        out = os.path.join(self.tmp.name, "out", "slots.json")
        sys.argv = ["wolf.py", "slots", "--game", self.game, "--out", out]
        self.assertEqual(wolf.main(), 0)
        with open(out, encoding="utf-8") as f:
            self.assertEqual(len(json.load(f)), 4)

    def test_strings_of_keeps_escapes(self):
        self.assertEqual(wolf.strings_of('"a\\"b","c"'), ['a\\"b', "c"])


if __name__ == "__main__":
    unittest.main()
