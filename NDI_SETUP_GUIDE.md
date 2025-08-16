# NDI SDK セットアップガイド

TouchDesigner等でNDIソースを受信するために、NDI SDKを手動でセットアップする手順です。

## 🎯 目標
- SmileSlideからTouchDesignerのNDI INにストリームを送信
- 実際のNDI SDKを使用してモックモードを解除
- **リアルタイム笑顔検出結果の即座送信**

## 📋 必要なファイル

### 1. NDI Runtime
- **ダウンロード**: https://www.ndi.tv/runtime/
- **説明**: NDIの基本機能を提供するランタイム

### 2. NDI SDK
- **ダウンロード**: https://www.ndi.tv/sdk/
- **説明**: 開発用のSDK（DLLファイルを含む）

## 🔧 セットアップ手順

### Step 1: NDI Runtimeのインストール
1. https://www.ndi.tv/runtime/ にアクセス
2. "Download NDI Runtime" をクリック
3. ダウンロードしたインストーラーを実行
4. インストール完了後、PCを再起動

### Step 2: NDI SDKのダウンロード
1. https://www.ndi.tv/sdk/ にアクセス
2. "Download NDI SDK" をクリック
3. ZIPファイルをダウンロード

### Step 3: DLLファイルの配置
1. ダウンロードしたZIPファイルを展開
2. `lib/x64/Processing.NDI.Lib.x64.dll` を探す
3. このDLLファイルをSmileSlideプロジェクトのルートディレクトリにコピー

```
SmileSlide/
├── Processing.NDI.Lib.x64.dll  ← ここに配置
├── main.py
├── ndi_manager.py
└── ...
```

### Step 4: 動作確認
1. SmileSlideを起動
2. NDI機能を有効化
3. TouchDesignerでNDI INノードを追加
4. "SmileSlide"ストリームを選択

## 🧪 テスト手順

### 1. NDIテストスクリプトの実行
```bash
python test_ndi_touchdesigner.py
```
このスクリプトは以下のテストパターンを送信します：
- カラーバーパターン（10秒）
- 笑顔テストパターン（10秒）
- グラデーションパターン（10秒）

### 2. TouchDesignerでの受信テスト
1. TouchDesignerを起動
2. NDI IN TOPノードを追加
3. **Source Name**: `SmileSlide_Test` を入力
4. **ExtraSearchIPs**: `127.0.0.1` を追加
5. テストパターンが受信されることを確認

### 3. SmileSlideでの実際の使用
1. SmileSlideを起動
2. NDI機能を有効化
3. 画像ディレクトリを選択
4. リアルタイム分析を開始
5. **笑顔が検出された瞬間に即座にNDI送信**

## 🎯 TouchDesignerでの詳細設定

### NDI IN TOPの設定
```
Source Name: SmileSlide
ExtraSearchIPs: 127.0.0.1
Format: Auto
```

### 代替設定（検出できない場合）
```
Source Name: SmileSlide
ExtraSearchIPs: 127.0.0.1,192.168.1.1
Format: BGRA
```

### ネットワーク設定
- **ファイアウォール**: NDIポート（5353）を許可
- **ネットワーク**: 同じセグメントにいることを確認
- **IPアドレス**: 静的IPの使用を推奨

## 🔍 トラブルシューティング

### NDIソースが見つからない場合

#### 1. ExtraSearchIPsの設定
TouchDesignerのNDI IN TOPで以下を試してください：
```
ExtraSearchIPs: 127.0.0.1
```
または
```
ExtraSearchIPs: 127.0.0.1,192.168.1.1,192.168.0.1
```

#### 2. NDI Studio Monitorでの確認
1. NDI Studio Monitorをダウンロード
2. https://www.ndi.tv/tools/ から入手
3. SmileSlideのストリームが表示されるか確認

#### 3. ファイアウォール設定
```
Windows Defender ファイアウォール:
- NDI Runtime (ndi_runtime.exe)
- Python (python.exe)
- ポート 5353 (UDP)
```

#### 4. ネットワーク設定
```
コマンドプロンプトで確認:
ipconfig /all
```
- 同じネットワークセグメントにいることを確認
- 静的IPの使用を推奨

### DLLエラーが発生する場合
1. **Visual C++ Redistributable**: 最新版をインストール
2. **DLL配置**: 正しい場所にDLLファイルがあるか確認
3. **権限**: 管理者権限で実行してみる

### ストリームが途切れる場合
1. **フレームレート**: 30fps以下に設定
2. **解像度**: 1920x1080以下に設定
3. **ネットワーク**: 帯域幅を確認

## 📊 期待される結果

セットアップが成功すると：
- SmileSlideのログに "NDI SDK initialized successfully" と表示
- NDI状態が "NDI: Ready" または "NDI: Streaming as 'SmileSlide'" と表示
- **笑顔検出された瞬間に即座にNDI送信**
- TouchDesignerで "SmileSlide" ストリームを受信可能

## 🎉 成功時の確認方法

### 1. SmileSlideログ
```
INFO - NDI SDK initialized successfully
INFO - NDI stream started: SmileSlide
INFO - 🎥 NDI: Sending image.jpg (Smile: 85.2%)
```

### 2. TouchDesigner
- NDI IN TOPで "SmileSlide" が表示される
- 画像が正常に受信される
- 笑顔検出結果付きの画像がリアルタイムで表示

### 3. NDI Studio Monitor
- ソース一覧に "SmileSlide" が表示される
- ストリームの詳細情報が確認できる

## 🚀 リアルタイム機能の特徴

### 新しい機能
- **即座送信**: 笑顔が検出された瞬間にNDI送信
- **リアルタイム性**: 解析完了を待たずに送信
- **効率的**: 笑顔度が閾値以上の画像のみ送信

### 送信タイミング
1. 画像解析開始
2. 笑顔検出実行
3. **笑顔度が閾値以上の場合、即座にNDI送信**
4. 画像リストに追加
5. スライドショー表示

## 📞 サポート

問題が解決しない場合は：
1. SmileSlideのログファイル（smileslide.log）を確認
2. NDI RuntimeとSDKのバージョンを確認
3. ネットワーク設定を確認
4. `test_ndi_touchdesigner.py` でテスト

---

**注意**: NDI SDKの使用には、NDIの利用規約に同意する必要があります。 