# 🎥 Spout SDK セットアップガイド

## 概要

SmileSlideでSpoutプロトコルを使用するためのSpout SDKセットアップガイドです。

## 📥 Spout SDKのダウンロード

### 方法1: GitHubからダウンロード
1. [Spout2 GitHub](https://github.com/leadedge/Spout2/releases) にアクセス
2. 最新のリリースをダウンロード
3. `Spout2.xxx.xxx.zip` ファイルをダウンロード

### 方法2: 公式サイトからダウンロード
1. [Spout公式サイト](https://spout.zeal.co/) にアクセス
2. Downloads セクションから最新版をダウンロード

## 📦 インストール手順

### 1. ZIPファイルを展開
```bash
# ダウンロードしたZIPファイルを展開
# 例: Spout2.007.011.zip
```

### 2. 必要なファイルをコピー
以下のファイルをシステムディレクトリにコピー：

#### 64bit Windows
```
C:\Windows\System32\SpoutLibrary.dll
```

#### 32bit Windows
```
C:\Windows\SysWOW64\SpoutLibrary.dll
```

#### 現在のディレクトリ
```
SmileSlideフォルダ\SpoutLibrary.dll
```

### 3. ファイルの配置
```bash
# 管理者権限でPowerShellを開く
# 以下のコマンドを実行

# 64bitシステムの場合
copy "SpoutLibrary.dll" "C:\Windows\System32\"

# 32bitシステムの場合
copy "SpoutLibrary.dll" "C:\Windows\SysWOW64\"

# 現在のディレクトリにもコピー
copy "SpoutLibrary.dll" "."
```

## ✅ インストール確認

### テストスクリプト
```bash
python -c "import ctypes; ctypes.CDLL('SpoutLibrary.dll'); print('✅ Spout SDK installed successfully')"
```

### SmileSlideでの確認
1. SmileSlideを起動
2. ログで「Spout protocol initialized successfully」を確認
3. プロトコルボタンで「SPOUT」が利用可能になる

## 🎯 TouchDesignerでの使用

### Spout In TOP設定
1. TouchDesignerでSpout In TOPを追加
2. Source Name: `SmileSlide`
3. Format: `Auto`
4. 笑顔検出画像がリアルタイムで表示

### トラブルシューティング
- **Spoutが検出されない場合**:
  1. SpoutLibrary.dllが正しくインストールされているか確認
  2. TouchDesignerを再起動
  3. ファイアウォールの設定を確認

- **画像が表示されない場合**:
  1. SmileSlideでSpoutプロトコルが有効になっているか確認
  2. 笑顔検出が正常に動作しているか確認
  3. ログメッセージを確認

## 🔧 代替手段

### 共有メモリプロトコル
Spoutが利用できない場合は、共有メモリプロトコルを使用：

```bash
# 受信テスト
python test_shared_memory_receiver.py
```

### 特徴
- 最も低レイテンシー
- 高効率
- カスタムアプリケーションとの連携

## 📝 注意事項

1. **管理者権限**: システムディレクトリへのコピーには管理者権限が必要
2. **アンチウイルス**: 一部のアンチウイルスソフトがDLLをブロックする場合がある
3. **バージョン互換性**: TouchDesignerのバージョンとSpout SDKの互換性を確認

## 🎉 完了

Spout SDKのインストールが完了すると、SmileSlideで以下の機能が利用可能になります：

- ✅ Spoutプロトコルでのリアルタイムストリーミング
- ✅ TouchDesignerとの連携
- ✅ 低レイテンシーでの画像転送
- ✅ 高品質な画像表示

---

**Happy Spouting! 🎥✨** 