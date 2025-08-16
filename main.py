#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SmileSlide - 笑顔検出スライドショーシステム
OpenCV Haar-like特徴分類器を使用して笑顔を検出し、リアルタイムでスライドショー表示

作者: AI Assistant
作成日: 2024
"""

import sys
import os
import logging
from pathlib import Path

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('smileslide.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

def check_dependencies():
    """必要な依存関係をチェック"""
    try:
        import cv2
        import numpy
        import PIL
        import tkinter
        logging.info("すべての依存関係が正常にインストールされています")
        return True
    except ImportError as e:
        logging.error(f"依存関係のインポートエラー: {e}")
        print("必要なパッケージがインストールされていません。")
        print("以下のコマンドを実行してください:")
        print("pip install -r requirements.txt")
        return False

def main():
    """メイン関数"""
    print("😊 SmileSlide - 笑顔検出スライドショーシステム")
    print("=" * 50)
    
    # 依存関係チェック
    if not check_dependencies():
        return
    
    try:
        # GUIアプリケーションを起動
        from slideshow_gui import main as gui_main
        gui_main()
        
    except KeyboardInterrupt:
        print("\nアプリケーションを終了します...")
    except Exception as e:
        logging.error(f"アプリケーションエラー: {e}")
        print(f"エラーが発生しました: {e}")

if __name__ == "__main__":
    main() 