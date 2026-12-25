# 忍者龍剣伝GB 摩天楼決戦 フルカラー化（NinjaRyukenden-DX-JP）

Marc Max さん・Ni0107 さんの「Ninja Gaiden Shadow DX」の色を、日本版の『忍者龍剣伝GB 摩天楼決戦』に入れるための作業環境です。
元ロムにあるバグの修正も入っています。ゲームボーイカラー専用です。

ROM と完成したパッチは入っていません。自分の ROM から組み立てます。

## 作り方

1. `in/jp.gb`（日本版、CRC32 `D2BE3397`）と `in/dx.gbc`（DX パッチを当てた後の ROM、CRC32 `920421F3`）を置く
2. `./build.sh` を実行する（Python 3 が必要。Pillow と fontTools は自動で入る）
3. `work/nrd.gbc`（ROM、CRC32 `604308D1`）と `work/忍者龍剣伝 摩天楼決戦 DX.ips` ができる

## 中身

| 場所 | 内容 |
|---|---|
| `tools/build.py` | 日本版に DX 版の色の処理を入れる（番地のずれも直す） |
| `tools/extra.py` | 日本版だけの部分（タイトルロゴ・文字の色）と、バグの修正 |
| `tools/dmgscr.py` | ゲームボーイカラー以外で起動したときの警告画面 |
| `tools/ips.py` | IPS パッチを作り、当てて確かめる |
| `tools/lz.py` `gbdis.py` `al.py` | 圧縮の展開・逆アセンブル・版どうしの比較 |
| `test/` | 自動テスト |
| `sameboy-harness/` | テスト用のエミュレーター（SameBoy を使う） |
| `third_party/dotgothic16/` | 警告画面の文字に使うフォント（SIL OFL 1.1） |

## 直したバグ

元ロムのバグ（番号は `tools/extra.py` のコメントと同じ）

- 5) 着地のとき一瞬横の動きが止まる
- 6) のけぞり中にアイテムを取るとダメージが消える
- 7) 記録を持たない物が消えるとき、31番の敵の出現の記録を上書きする
- 8) 左＋A で足場に跳び乗ると少し高く跳ぶ
- 9) 低いすき間に体が半分入った状態で立てる
- 10) 壁や角に少しめり込む
- 11) 4面ボスの狙いの表の誤りと、上や真横に飛ぶと戻ってこない処理
- 12) のけぞり中に押されると壁を無視する
- 13) サウンドテストでスタート＋セレクトを押すとフリーズする

DX 版にあった不具合

- 3) エンディングでリュウの上に黒い帯が出る

## 追加した機能

- 難易度（かんたん・ふつう・むずかしい）：タイトル画面の左右で選ぶ。変わるのは受けるダメージだけ（半分・そのまま・2倍）。`c0a4` に持つ（`tools/extra.py` の最後。テストは `test/diff.py`）

## テスト

```
./sameboy-harness/setup.sh build        # 最初に1回
./test/mk.sh                            # タイトル画面のステートを作る（ROM を作り直したら毎回）
python3 test/geo.py                     # 各エリアの地形を書き出す（最初に1回）
python3 test/fuzz.py work/nrd.gbc n cgb 450 1   # 自動プレイ
```

必ずこのフォルダの一番上から実行します。`NOFIX=1 python3 tools/build.py work/old.gbc` で、元ロムのバグ修正（5〜13）を入れない ROM ができます（比べる用）。

`test/last2.py`（ラスボスの2つの姿からエンディングまで）、`test/lift.py`（最後の昇降機）、`test/menu.py`（メニュー）、`test/life.py`・`test/leak.py`（全エリアの自動プレイ）は、元ロム（`j`）と修正後（`n`）の両方で動く。先に `python3 test/last.py 1 n 10 0` でラスボスの部屋のステートを作る。

### 通しプレイ

`test/play/full.inp` は、電源を入れてからエンディングの最後まで進むボタン操作の記録（無敵・ワープなし、1フレーム1バイト）。`604308D1` の ROM で確かめてある。

```
./test/play/build.sh
mkdir -p run/shot
./run/replay work/nrd.gbc sameboy-harness/bin/cgb_boot.bin test/play/full.inp run/shot 150
```

`run/play` は、この記録を自動で作り直すプログラム（ROM を変えたとき用）。

まだ確かめていないこと：無敵を使わない通しプレイ、実機。
