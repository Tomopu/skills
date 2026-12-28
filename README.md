# dev-harness

個人開発のどのプロジェクトでも使う、Claude Code 用の共通スキル。これまでの開発で受けたフィードバックを、特定のアプリに寄らない形にまとめている。

Claude に細かい手順は渡さず、**ゴールと評価方法を決め、守る基準だけを渡す**ことを方針にしている。

| ファイル | 内容 |
|---|---|
| [`SKILL.md`](skills/dev-harness/SKILL.md) | 入口。ゴールの決め方と、場面ごとに読むもの |
| [`design.md`](skills/dev-harness/references/design.md) | 余白、角丸、文字、アイコン、色、動き |
| [`patent.md`](skills/dev-harness/references/patent.md) | 機能を実装する前の、特許・意匠・商標の調べ方 |
| [`working.md`](skills/dev-harness/references/working.md) | 検証、報告、Git、文章の決まり |
| [`updating.md`](skills/dev-harness/references/updating.md) | 新しいフィードバックの足し方 |
| [`core.md`](hooks/core.md) | セッションの開始時に毎回読み込む7行 |

## 入れ方

どの PC でも同じ。ターミナルで実行する。

```bash
claude plugin marketplace add Tomopu/dev-harness
```

```bash
claude plugin install dev-harness@dev-harness
```

新しいセッションから有効になる。頼み方はいつもどおりでよい。はっきり呼びたい時は `/dev-harness:dev-harness` と打つ。

## 更新

```bash
claude plugin marketplace update dev-harness
```

```bash
claude plugin update dev-harness@dev-harness
```

## 書き換える時

clone したフォルダで編集する。最初に1回だけ、コミット前の検査を有効にする。

```bash
git config core.hooksPath .githooks
```

電話番号、住所、メールアドレス、鍵などが混ざっていると、コミットが止まる。人名や取引先名も調べるには、`~/.config/dev-harness/private-terms.txt` に1行1語で書く（このファイルは公開しない）。

内容を変えたら、`.claude-plugin/plugin.json` の `version` を上げる。上げないと、他の PC に更新が届かない。

## 注意

特許の手順は、公開前の一次調査のためのもの。法律上の助言ではなく、問題がないことを保証しない。
