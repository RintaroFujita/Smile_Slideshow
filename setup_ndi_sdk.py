#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NDI SDK Setup Script
NDI SDKのダウンロードとセットアップを行うスクリプト

作者: AI Assistant
作成日: 2024
"""

import os
import sys
import subprocess
import urllib.request
import zipfile
import shutil
import logging
from pathlib import Path

def download_ndi_sdk():
    """NDI SDKをダウンロード"""
    print("🎥 NDI SDKのダウンロードを開始します...")
    
    # NDI SDKのダウンロードURL（最新版）
    ndi_sdk_url = "https://download.ndi.tv/SDK/NDI_SDK_Windows.zip"
    download_path = "NDI_SDK_Windows.zip"
    extract_path = "NDI_SDK"
    
    try:
        print(f"📥 NDI SDKをダウンロード中: {ndi_sdk_url}")
        urllib.request.urlretrieve(ndi_sdk_url, download_path)
        print("✅ ダウンロードが完了しました")
        
        # ZIPファイルを展開
        print("📦 ZIPファイルを展開中...")
        with zipfile.ZipFile(download_path, 'r') as zip_ref:
            zip_ref.extractall(extract_path)
        print("✅ 展開が完了しました")
        
        # DLLファイルをコピー
        dll_source = os.path.join(extract_path, "lib", "x64", "Processing.NDI.Lib.x64.dll")
        dll_dest = "Processing.NDI.Lib.x64.dll"
        
        if os.path.exists(dll_source):
            shutil.copy2(dll_source, dll_dest)
            print(f"✅ DLLファイルをコピーしました: {dll_dest}")
        else:
            print("❌ DLLファイルが見つかりませんでした")
            return False
        
        # 一時ファイルを削除
        os.remove(download_path)
        shutil.rmtree(extract_path)
        print("🧹 一時ファイルを削除しました")
        
        return True
        
    except Exception as e:
        print(f"❌ ダウンロード中にエラーが発生しました: {e}")
        return False

def check_ndi_installation():
    """NDIのインストール状況をチェック"""
    print("\n🔍 NDIのインストール状況をチェック中...")
    
    # 一般的なNDIインストールパス
    ndi_paths = [
        "C:\\Program Files\\NDI",
        "C:\\Program Files (x86)\\NDI",
        "Processing.NDI.Lib.x64.dll"  # カレントディレクトリ
    ]
    
    for path in ndi_paths:
        if os.path.exists(path):
            print(f"✅ NDIが見つかりました: {path}")
            return True
    
    print("❌ NDIが見つかりませんでした")
    return False

def install_ndi_runtime():
    """NDI Runtimeのインストール"""
    print("\n📦 NDI Runtimeのインストールを試行中...")
    
    # NDI RuntimeのダウンロードURL
    runtime_url = "https://download.ndi.tv/SDK/NDI_Runtime_Windows.zip"
    download_path = "NDI_Runtime_Windows.zip"
    extract_path = "NDI_Runtime"
    
    try:
        print(f"📥 NDI Runtimeをダウンロード中: {runtime_url}")
        urllib.request.urlretrieve(runtime_url, download_path)
        print("✅ ダウンロードが完了しました")
        
        # ZIPファイルを展開
        print("📦 ZIPファイルを展開中...")
        with zipfile.ZipFile(download_path, 'r') as zip_ref:
            zip_ref.extractall(extract_path)
        print("✅ 展開が完了しました")
        
        # インストーラーを実行
        installer_path = os.path.join(extract_path, "NDI_Runtime_Setup.exe")
        if os.path.exists(installer_path):
            print("🚀 NDI Runtimeインストーラーを実行中...")
            subprocess.run([installer_path, "/S"], check=True)  # サイレントインストール
            print("✅ NDI Runtimeのインストールが完了しました")
        else:
            print("❌ インストーラーが見つかりませんでした")
            return False
        
        # 一時ファイルを削除
        os.remove(download_path)
        shutil.rmtree(extract_path)
        print("🧹 一時ファイルを削除しました")
        
        return True
        
    except Exception as e:
        print(f"❌ インストール中にエラーが発生しました: {e}")
        return False

def test_ndi_functionality():
    """NDI機能のテスト"""
    print("\n🧪 NDI機能のテストを開始します...")
    
    try:
        from ndi_manager import NDIManager
        
        # NDIマネージャーを作成
        ndi_manager = NDIManager()
        
        # 利用可能性をチェック
        if ndi_manager.is_available():
            print("✅ NDIマネージャーが正常に初期化されました")
            print(f"📊 NDI状態: {ndi_manager.get_status()}")
            
            if not ndi_manager.is_mock_mode():
                print("🎉 実際のNDI SDKが使用可能です！")
                
                # ストリーム開始テスト
                print("🎬 NDIストリーム開始テスト...")
                success = ndi_manager.start_stream(
                    stream_name="SmileSlide_Test",
                    resolution=(1280, 720),
                    frame_rate=30
                )
                
                if success:
                    print("✅ NDIストリームが正常に開始されました")
                    
                    # テストフレーム送信
                    import numpy as np
                    test_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
                    test_frame[:] = [255, 0, 0]  # 赤色のフレーム
                    
                    frame_success = ndi_manager.send_frame(test_frame)
                    if frame_success:
                        print("✅ テストフレームの送信が成功しました")
                        print("🎯 TouchDesigner等で「SmileSlide_Test」ストリームを受信できます")
                    else:
                        print("❌ テストフレームの送信に失敗しました")
                    
                    # ストリーム停止
                    ndi_manager.stop_stream()
                    print("⏹️ NDIストリームを停止しました")
                    
                else:
                    print("❌ NDIストリームの開始に失敗しました")
            else:
                print("⚠️ モックモードで動作しています")
        else:
            print("❌ NDIマネージャーの初期化に失敗しました")
            
    except Exception as e:
        print(f"❌ NDI機能のテスト中にエラーが発生しました: {e}")

def main():
    """メイン関数"""
    print("🎥 SmileSlide NDI SDKセットアップ")
    print("=" * 50)
    
    # 1. 既存のNDIインストールをチェック
    if check_ndi_installation():
        print("✅ NDIが既にインストールされています")
    else:
        print("❌ NDIが見つかりませんでした")
        
        # 2. NDI Runtimeのインストールを試行
        print("\n📦 NDI Runtimeのインストールを試行します...")
        if install_ndi_runtime():
            print("✅ NDI Runtimeのインストールが完了しました")
        else:
            print("⚠️ NDI Runtimeのインストールに失敗しました")
            print("手動でNDI Runtimeをインストールしてください:")
            print("https://www.ndi.tv/runtime/")
    
    # 3. NDI SDKのダウンロード
    print("\n📥 NDI SDKのダウンロードを試行します...")
    if download_ndi_sdk():
        print("✅ NDI SDKのダウンロードが完了しました")
    else:
        print("⚠️ NDI SDKのダウンロードに失敗しました")
        print("手動でNDI SDKをダウンロードしてください:")
        print("https://www.ndi.tv/sdk/")
    
    # 4. NDI機能のテスト
    test_ndi_functionality()
    
    print("\n🎉 NDI SDKセットアップが完了しました！")
    print("SmileSlideを起動してNDI機能をお試しください。")

if __name__ == "__main__":
    main() 