#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SmileSlide デモスクリプト
笑顔検出機能をテストするためのサンプルスクリプト
"""

import cv2
import numpy as np
import os
from smile_detector import SmileDetector

def create_test_image():
    """テスト用の画像を作成（笑顔の絵文字）"""
    # 200x200の画像を作成
    img = np.ones((200, 200, 3), dtype=np.uint8) * 255
    
    # 笑顔の絵文字を描画（簡易版）
    # 顔の輪郭（円）
    cv2.circle(img, (100, 100), 80, (0, 0, 0), 2)
    
    # 目
    cv2.circle(img, (75, 80), 8, (0, 0, 0), -1)
    cv2.circle(img, (125, 80), 8, (0, 0, 0), -1)
    
    # 笑顔の口（弧）
    cv2.ellipse(img, (100, 110), (25, 15), 0, 0, 180, (0, 0, 0), 3)
    
    return img

def demo_smile_detection():
    """笑顔検出のデモ"""
    print("😊 SmileSlide デモ - 笑顔検出テスト")
    print("=" * 40)
    
    # 笑顔検出器を初期化
    detector = SmileDetector()
    
    # テスト画像を作成
    test_img = create_test_image()
    test_path = "test_smile.jpg"
    cv2.imwrite(test_path, test_img)
    
    print(f"テスト画像を作成: {test_path}")
    
    # 笑顔検出を実行
    print("笑顔検出を実行中...")
    smile_score, face_count, processed_img = detector.detect_smile(test_path)
    
    print(f"検出結果:")
    print(f"  笑顔度: {smile_score:.1f}%")
    print(f"  検出された顔の数: {face_count}")
    
    # 処理済み画像を保存
    if processed_img is not None:
        result_path = "test_result.jpg"
        cv2.imwrite(result_path, processed_img)
        print(f"処理済み画像を保存: {result_path}")
    
    # テストファイルを削除
    if os.path.exists(test_path):
        os.remove(test_path)
    
    print("\nデモ完了！")

def demo_directory_analysis():
    """ディレクトリ分析のデモ"""
    print("\n📁 ディレクトリ分析デモ")
    print("=" * 30)
    
    # テストディレクトリを作成
    test_dir = "test_images"
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)
    
    # 複数のテスト画像を作成
    for i in range(3):
        img = create_test_image()
        # 少し異なる笑顔度の画像を作成
        if i == 0:
            # 大きな笑顔
            cv2.ellipse(img, (100, 110), (30, 20), 0, 0, 180, (0, 0, 0), 4)
        elif i == 1:
            # 中程度の笑顔
            cv2.ellipse(img, (100, 110), (25, 15), 0, 0, 180, (0, 0, 0), 3)
        else:
            # 小さな笑顔
            cv2.ellipse(img, (100, 110), (20, 10), 0, 0, 180, (0, 0, 0), 2)
        
        cv2.imwrite(os.path.join(test_dir, f"smile_{i+1}.jpg"), img)
    
    print(f"テストディレクトリを作成: {test_dir}")
    
    # ディレクトリ分析を実行
    detector = SmileDetector()
    results = detector.analyze_directory(test_dir)
    
    print("分析結果:")
    for i, (path, smile_score, face_count) in enumerate(results):
        filename = os.path.basename(path)
        print(f"  {filename}: 笑顔度 {smile_score:.1f}%, 顔の数 {face_count}")
    
    # 笑顔度でソート
    results.sort(key=lambda x: x[1], reverse=True)
    print("\n笑顔度順（降順）:")
    for i, (path, smile_score, face_count) in enumerate(results):
        filename = os.path.basename(path)
        print(f"  {i+1}. {filename}: {smile_score:.1f}%")
    
    # テストディレクトリを削除
    import shutil
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    
    print(f"\nテストディレクトリを削除: {test_dir}")

def main():
    """メインデモ関数"""
    try:
        # 基本的な笑顔検出デモ
        demo_smile_detection()
        
        # ディレクトリ分析デモ
        demo_directory_analysis()
        
        print("\n🎉 すべてのデモが完了しました！")
        print("実際の画像でテストするには、main.pyを実行してください。")
        
    except Exception as e:
        print(f"デモ実行中にエラーが発生しました: {e}")

if __name__ == "__main__":
    main() 