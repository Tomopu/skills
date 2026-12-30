# Tomopu's Skills

個人開発で毎日使っているスキル。デザインの好み、特許の事前確認、検証の決まりをまとめたもの。

Claude Code で使う。これまでの開発で出したフィードバックを、特定のアプリに寄らない形に直してある。

Claude に細かい手順は渡さず、**ゴールと評価方法を決め、守る基準だけを渡す**ことを方針にしている。

| ファイル | 内容 |
|---|---|
| [`SKILL.md`](skills/tomopu/SKILL.md) | 入口。ゴールの決め方と、場面ごとに読むもの |
| [`design.md`](skills/tomopu/references/design.md) | 余白、角丸、文字、アイコン、色、動き |
| [`patent.md`](skills/tomopu/references/patent.md) | 機能を実装する前の、特許・意匠・商標の調べ方 |
| [`working.md`](skills/tomopu/references/working.md) | 検証、報告、Git、文章の決まり |
| [`writing.md`](skills/tomopu/references/writing.md) | 日本語の文章と、画像の載せ方の決まり |
| [`updating.md`](skills/tomopu/references/updating.md) | 新しいフィードバックの足し方 |
| [`core.md`](hooks/core.md) | セッションの開始時に毎回読み込む8行 |

### 開発完了報告書のスキル

[`project-report`](skills/project-report/SKILL.md) は、開発が終わった時に、成果と課題をまとめた報告書（A4 横の PDF）を作る。「報告書を作って」と頼むと動く。はっきり呼びたい時は `/tomopu:project-report` と打つ。

## 入れ方

どの PC でも同じ。ターミナルで実行する。

```bash
claude plugin marketplace add Tomopu/skills
```

```bash
claude plugin install tomopu@tomopu
```

新しいセッションから有効になる。頼み方はいつもどおりでよい。はっきり呼びたい時は `/tomopu:tomopu` と打つ。

## 更新

```bash
claude plugin marketplace update tomopu
```

```bash
claude plugin update tomopu@tomopu
```

## 書き換える時

clone したフォルダで編集する。最初に1回だけ、コミット前の検査を有効にする。

```bash
git config core.hooksPath .githooks
```

電話番号、住所、メールアドレス、鍵などが混ざっていると、コミットが止まる。人名や取引先名も調べるには、`~/.config/tomopu-skills/private-terms.txt` に1行1語で書く（このファイルは公開しない）。

内容を変えたら、`.claude-plugin/plugin.json` の `version` を上げる。上げないと、他の PC に更新が届かない。

## 注意

特許の手順は、公開前の一次調査のためのもの。法律上の助言ではなく、問題がないことを保証しない。
