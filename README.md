# 1枚の絵を、回せる3D空間にする（AIチームに依頼してみた記録）

**デモ: https://sunwood-ai-labs.github.io/one-image-3d-with-ghost-bots/** （ドラッグで回転、ダブルクリックで正面）

[![回転させた画面](media/orbit.png)](media/orbit.mp4)

[かぶまるさん（@kabumaru555）の投稿](https://x.com/kabumaru555/status/2131043980486004759)を見て、
「これについて調査して、実験を企画してやってみる」と受付に頼んだ記録です。
受付（Claude Code）が、[The Harness](https://github.com/EvolvingLMMs-Lab/the-harness) の Ghost Bot 3体に順に渡しました。

## 今回やったこと・やっていないこと

- やった: 色・深度・法線の3枚から、Three.js で回せるメッシュを作り、頂点数・三角形数・FPS を測った
- 入力は [playbanana3](https://github.com/xikhar/playbanana3) の公開サンプル「Cellar」です。このリポジトリでは画像生成モデルを呼んでいません
- 元の投稿にある九龍城の画像、雨とネオンの演出は、試していません

| 項目 | 結果 |
| --- | ---: |
| 頂点数 | 258,234 |
| 三角形数 | 502,558 |
| 平均 FPS（RTX 3060、ヘッドレス Chrome、1920×1080、約12秒で1周） | 59.95 |

1枚の画像から作るので、回すと見えていなかった部分が欠けます。詳しくは [docs/RESULT.md](docs/RESULT.md)。

## プロンプト

| 順 | 内容 | 全文 |
| --- | --- | --- |
| 1 | 受付 → シルフィ（調査と企画） | [01-research.md](prompts/01-research.md) |
| - | シルフィが書いた実験企画 | [00-plan-by-sylphy.md](prompts/00-plan-by-sylphy.md) |
| 2 | 受付 → リゼ（実験） | [02-experiment.md](prompts/02-experiment.md) |
| 3 | 受付 → クロエ（検品） | [03-inspection.md](prompts/03-inspection.md) |
| 4 | 受付 → リゼ（動画） | [04-video.md](prompts/04-video.md) |

各ボットの人格ファイルは [prompts/personas](prompts/personas)、シルフィの作業フォルダに The Harness が書き出した指示ファイルは [prompts/system](prompts/system) にあります（リゼとクロエの分はファイルとして残っていません）。

最初の依頼:

````text
https://x.com/kabumaru555/status/2131043980486004759

試しに、これについて調査して、実験を企画してやってみるところの依頼してみて

(受付より: 実験の実行は後でリゼ｜制作担当に引き継ぎます。あなたは調査と実験の企画までをお願いします。)
````

### 公開していないもの

Codex や Claude Code の利用者個人の共通指示、各 CLI やモデルの内部システムプロンプト、ツール呼び出しの記録は入れていません。
ボットの動きにはこれらも影響します。

## 手元で動かす

```bash
cd docs
python -m http.server 8000   # http://127.0.0.1:8000 を開く
python build.py              # 3枚の画像からメッシュを作り直す (NumPy, Pillow)
python measure.py            # 計測 (Playwright と Chrome)
```

## クレジット

- アイデアの元: [@kabumaru555 さんの投稿](https://x.com/kabumaru555/status/2131043980486004759)
- 入力画像と深度の復号方法: [playbanana3](https://github.com/xikhar/playbanana3)（MIT、[ライセンス](docs/PLAYBANANA3-LICENSE.txt)）
- 描画: [Three.js](https://threejs.org/)（MIT、[ライセンス](docs/THREE-LICENSE.txt)）
