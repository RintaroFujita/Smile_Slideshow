#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NDI TouchDesigner Test Script
TouchDesignerでのNDI検出をテストするスクリプト

作者: AI Assistant
作成日: 2024
"""

import cv2
import numpy as np
import time
import logging
from ndi_manager import NDIManager

def create_test_pattern(width=1920, height=1080, pattern_type="color_bars"):
    """テストパターンを作成"""
    if pattern_type == "color_bars":
        # カラーバーパターン
        image = np.zeros((height, width, 3), dtype=np.uint8)
        bar_width = width // 8
        
        colors = [
            [255, 255, 255],  # 白
            [255, 255, 0],    # 黄
            [0, 255, 255],    # シアン
            [0, 255, 0],      # 緑
            [255, 0, 255],    # マゼンタ
            [255, 0, 0],      # 赤
            [0, 0, 255],      # 青
            [0, 0, 0]         # 黒
        ]
        
        for i, color in enumerate(colors):
            start_x = i * bar_width
            end_x = (i + 1) * bar_width
            image[:, start_x:end_x] = color
            
    elif pattern_type == "smile_test":
        # 笑顔テストパターン
        image = np.ones((height, width, 3), dtype=np.uint8) * 128
        
        # 顔の輪郭（円）
        center = (width // 2, height // 2)
        radius = min(width, height) // 4
        cv2.circle(image, center, radius, (255, 255, 255), 2)
        
        # 目（2つの円）
        eye_radius = radius // 6
        left_eye = (center[0] - radius // 3, center[1] - radius // 4)
        right_eye = (center[0] + radius // 3, center[1] - radius // 4)
        cv2.circle(image, left_eye, eye_radius, (255, 255, 255), -1)
        cv2.circle(image, right_eye, eye_radius, (255, 255, 255), -1)
        
        # 笑顔（弧）
        smile_center = (center[0], center[1] + radius // 4)
        smile_radius = radius // 2
        cv2.ellipse(image, smile_center, (smile_radius, smile_radius // 2), 
                   0, 0, 180, (255, 255, 255), 3)
        
        # テキスト
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(image, "SmileSlide Test", (50, 100), font, 2, (255, 255, 255), 3)
        cv2.putText(image, "TouchDesigner NDI Test", (50, height - 100), font, 1.5, (255, 255, 255), 2)
        
    else:
        # デフォルト：グラデーション
        image = np.zeros((height, width, 3), dtype=np.uint8)
        for y in range(height):
            for x in range(width):
                image[y, x] = [
                    int(255 * x / width),      # R
                    int(255 * y / height),     # G
                    int(255 * (x + y) / (width + height))  # B
                ]
    
    return image

def test_ndi_stream():
    """NDIストリームのテスト"""
    print("🎥 NDI TouchDesigner Test")
    print("=" * 50)
    
    # NDIマネージャーを作成
    ndi_manager = NDIManager()
    
    if not ndi_manager.is_available():
        print("❌ NDIが利用できません")
        return False
    
    print(f"📊 NDI状態: {ndi_manager.get_status()}")
    
    if ndi_manager.is_mock_mode():
        print("⚠️ モックモードで動作しています")
        print("実際のNDI SDKをインストールしてください")
        return False
    
    # ストリーム開始
    stream_name = "SmileSlide_Test"
    resolution = (1280, 720)
    frame_rate = 30
    
    print(f"🎬 NDIストリームを開始: {stream_name}")
    print(f"📐 解像度: {resolution[0]}x{resolution[1]}")
    print(f"🎞️ フレームレート: {frame_rate}fps")
    
    success = ndi_manager.start_stream(stream_name, resolution, frame_rate)
    if not success:
        print("❌ NDIストリームの開始に失敗しました")
        return False
    
    print("✅ NDIストリームが開始されました")
    print("\n🎯 TouchDesignerでの設定:")
    print(f"   - NDI IN TOPのSource Name: {stream_name}")
    print("   - ExtraSearchIPs: 127.0.0.1")
    print("   - または、NDI Studio Monitorで確認")
    
    # テストパターンを送信
    patterns = ["color_bars", "smile_test", "gradient"]
    pattern_names = ["カラーバー", "笑顔テスト", "グラデーション"]
    
    try:
        for i, (pattern, name) in enumerate(zip(patterns, pattern_names)):
            print(f"\n🎨 パターン送信中: {name}")
            
            # テストパターンを作成
            test_image = create_test_pattern(resolution[0], resolution[1], pattern)
            
            # 10秒間送信
            for frame in range(frame_rate * 10):  # 10秒間
                success = ndi_manager.send_frame(test_image)
                if success:
                    if frame % frame_rate == 0:  # 1秒ごとにログ
                        print(f"   📤 フレーム送信中... ({frame // frame_rate + 1}/10秒)")
                else:
                    print(f"   ❌ フレーム送信に失敗: フレーム {frame}")
                
                time.sleep(1.0 / frame_rate)
            
            print(f"   ✅ {name}パターンの送信完了")
        
        print("\n🎉 すべてのテストパターンの送信が完了しました")
        
    except KeyboardInterrupt:
        print("\n⏹️ ユーザーによって停止されました")
    except Exception as e:
        print(f"\n❌ エラーが発生しました: {e}")
    finally:
        # ストリーム停止
        ndi_manager.stop_stream()
        print("⏹️ NDIストリームを停止しました")
    
    return True

def main():
    """メイン関数"""
    print("🎥 SmileSlide NDI TouchDesigner Test")
    print("=" * 50)
    
    # NDI機能のテスト
    success = test_ndi_stream()
    
    if success:
        print("\n🎉 テストが完了しました！")
        print("TouchDesignerでNDI IN TOPを追加してテストしてください。")
    else:
        print("\n❌ テストに失敗しました")
        print("NDI SDKのインストールを確認してください。")

if __name__ == "__main__":
    main() 