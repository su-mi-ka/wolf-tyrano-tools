# wolf-tyrano-tools

WOLF RPG エディター（ウディタ）とティラノスクリプトのゲームを、外から（スクリプトやエージェントから）扱うための小さな道具です。

エンジン本体は入っていません。どちらも規約で本体の再配布が禁止されているので、ご自分で手に入れた物を置いて使ってください。

- WOLF RPG エディター: https://silversecond.com/WolfRPGEditor/
- ティラノスクリプト: https://tyrano.jp/

動作は Windows・Python 3.10 以上です。

## wolf/ — ウディタ

ウディタ 3.736（無料版）で確かめました。書き換えるのは公式の TXT（`Data_AutoTXT`）だけで、`.dat` や `.mps` を直には書きません。

```
python -I -X utf8 wolf/wolf.py export  [--game <ゲームのフォルダ>] [--target ALL|BASIC|MAP]
python -I -X utf8 wolf/wolf.py import  [--game <ゲームのフォルダ>] [--target ALL|BASIC|MAP]
python -I -X utf8 wolf/wolf.py slots   [--game <ゲームのフォルダ>] [--out out/slots.json]
python -I -X utf8 wolf/wolf.py shot <名前> "wait:6,shot:title,key:RETURN,wait:5,shot:msg1" [--game ...]
```

- `export` … `Editor.exe -txtoutput` で Data を TXT へ書き出します（窓は出ません）。
- `import` … `Editor.exe -txtinput` で TXT を Data へ戻します。戻した後は `export` し直して、差分が直したかった行だけかを確かめてください。
- `slots` … マップのイベント・コモンイベントにある文章（101）と選択肢（102）の置き場所を一覧にします（マップ／イベント／ページ／何行目）。
- `shot` … `Game.exe` を起こし、キーを順に押して画面を撮ります（Pillow が要ります）。押せるキーは RETURN SPACE Z X ESCAPE UP DOWN LEFT RIGHT です。撮影の間はゲームの窓が前に出ます。

`--game` を省くと、このフォルダの `game/` を見ます。

ほかに二つあります。

- `wolf/clickbtn.py <プロセス名> <ボタンの文字>` … 指定したプロセスの窓の中から、その文字のボタンを探して押します（psutil が要ります）。
- `wolf/mcp_probe.py <URL> [道具の名前] [引数のJSON]` … MCP サーバー（例えば Wodistant の MCP）に繋いで、道具の一覧を出したり一つ呼んだりします。

### TXT の形（ウディタ 3.736 で測った物）

- UTF-8・CRLF。マップは `[EVENTDATA_TEXT_OUTPUT]` の中に `EVENT_ID` `EVENT_NAME` `EVENT_X/Y` と、ページごとの `WoditorEvCOMMAND_START`〜`END` があります。
- コマンドの一行は `[コード][数値の数,文字列の数]<字下げ>(数値,...)("文字列",...)` です。文章が 101、選択肢が 102 です。
- `[COMMAND_TEXT_START]`〜`END` は人が読むための写しで、読み込みの正本は `WoditorEvCOMMAND` の側です。

## tyrano/ — ティラノスクリプト

```
python -I -X utf8 tyrano/shot.py <ゲームのフォルダ> <絵を置くフォルダ>
```

ゲームのフォルダ（`index.html` のある所）を手元の HTTP（127.0.0.1:8743）で開き、窓を出さない Chromium で `index.html?smoke=1` を開いて、クリックを二回しながら三枚撮ります。Playwright（無ければ patchright）が要ります。`?smoke=1` で確かめ用の場面へ飛ぶかどうかは、ゲームの側の作りによります。

## 柵

```
python -I -m unittest discover -s tests
```

`slots` の読み方を、手で書いた小さな TXT で確かめます。エンジン本体は要りません。

## ライセンス

MIT（このリポジトリの道具だけ）。WOLF RPG エディターとティラノスクリプトは、それぞれの規約に従ってください。
