#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NDI Library Installer and Tester
NDIライブラリのインストールとテストを行うスクリプト

作者: AI Assistant
作成日: 2024
"""

import subprocess
import sys
import os
import logging

def install_ndi_libraries():
    """NDIライブラリをインストール"""
    print("🎥 NDIライブラリのインストールを開始します...")
    
    # インストール対象のライブラリ
    libraries = [
        "PyNDI",
        "ndi-python",
        "python-ndi"
    ]
    
    for lib in libraries:
        try:
            print(f"📦 {lib} をインストール中...")
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", lib
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✅ {lib} のインストールが完了しました")
            else:
                print(f"❌ {lib} のインストールに失敗しました: {result.stderr}")
                
        except Exception as e:
            print(f"❌ {lib} のインストール中にエラーが発生しました: {e}")

def test_ndi_libraries():
    """NDIライブラリのテスト"""
    print("\n🧪 NDIライブラリのテストを開始します...")
    
    # テスト対象のライブラリ
    test_libs = [
        ("PyNDI", "import PyNDI"),
        ("ndi-python", "import ndi"),
        ("NDIlib", "import NDIlib"),
        ("python-ndi", "import ndi")
    ]
    
    available_libs = []
    
    for lib_name, import_statement in test_libs:
        try:
            exec(import_statement)
            print(f"✅ {lib_name} が利用可能です")
            available_libs.append(lib_name)
        except ImportError:
            print(f"❌ {lib_name} は利用できません")
        except Exception as e:
            print(f"⚠️ {lib_name} でエラーが発生しました: {e}")
    
    return available_libs

def test_ndi_manager():
    """NDIマネージャーのテスト"""
    print("\n🔧 NDIマネージャーのテストを開始します...")
    
    try:
        from ndi_manager import NDIManager
        
        # NDIマネージャーを作成
        ndi_manager = NDIManager()
        
        # 利用可能性をチェック
        if ndi_manager.is_available():
            print("✅ NDIマネージャーが正常に初期化されました")
            print(f"📊 NDI状態: {ndi_manager.get_status()}")
            
            # ストリーム開始テスト
            print("🎬 NDIストリーム開始テスト...")
            success = ndi_manager.start_stream(
                stream_name="TestStream",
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
                else:
                    print("❌ テストフレームの送信に失敗しました")
                
                # ストリーム停止
                ndi_manager.stop_stream()
                print("⏹️ NDIストリームを停止しました")
                
            else:
                print("❌ NDIストリームの開始に失敗しました")
        else:
            print("❌ NDIマネージャーの初期化に失敗しました")
            
    except Exception as e:
        print(f"❌ NDIマネージャーのテスト中にエラーが発生しました: {e}")

def main():
    """メイン関数"""
    print("🎥 SmileSlide NDI機能セットアップ")
    print("=" * 50)
    
    # 1. NDIライブラリのインストール
    install_ndi_libraries()
    
    # 2. 利用可能なライブラリのテスト
    available_libs = test_ndi_libraries()
    
    if not available_libs:
        print("\n⚠️ 利用可能なNDIライブラリが見つかりませんでした")
        print("NDI機能を使用するには、以下のいずれかをインストールしてください:")
        print("- PyNDI: pip install PyNDI")
        print("- ndi-python: pip install ndi-python")
        print("- NDI SDK: https://www.ndi.tv/sdk/")
        return
    
    # 3. NDIマネージャーのテスト
    test_ndi_manager()
    
    print("\n🎉 NDI機能のセットアップが完了しました！")
    print("SmileSlideを起動してNDI機能をお試しください。")

if __name__ == "__main__":
    main() 