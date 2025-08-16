import cv2
import numpy as np
import os
from typing import List, Tuple, Optional
import logging
import warnings

# libpng警告を抑制
warnings.filterwarnings('ignore', category=UserWarning, module='PIL')

class SmileDetector:
    """OpenCV Haar-like特徴分類器を使用した笑顔検出クラス"""
    
    def __init__(self):
        """笑顔検出器を初期化"""
        self.face_cascade = None
        self.smile_cascade = None
        self._load_cascades()
        
    def _load_cascades(self):
        """OpenCVのカスケード分類器を読み込み"""
        try:
            # OpenCVのインストールパスからカスケードファイルを探す
            opencv_path = cv2.__file__
            cascade_path = os.path.join(os.path.dirname(opencv_path), 'data')
            
            # 顔検出用カスケード
            face_cascade_path = os.path.join(cascade_path, 'haarcascade_frontalface_default.xml')
            if os.path.exists(face_cascade_path):
                self.face_cascade = cv2.CascadeClassifier(face_cascade_path)
            else:
                # 代替パスを試す
                self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            
            # 笑顔検出用カスケード（添付されたファイルを使用）
            smile_cascade_path = "haarcascade_smile.xml"  # 添付されたファイルを使用
            if os.path.exists(smile_cascade_path):
                self.smile_cascade = cv2.CascadeClassifier(smile_cascade_path)
                logging.info(f"Custom smile cascade loaded from: {smile_cascade_path}")
            else:
                # フォールバック: OpenCVの標準ファイル
                smile_cascade_path = os.path.join(cascade_path, 'haarcascade_smile.xml')
                if os.path.exists(smile_cascade_path):
                    self.smile_cascade = cv2.CascadeClassifier(smile_cascade_path)
                else:
                    # 代替パスを試す
                    self.smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
            
            if self.face_cascade.empty() or self.smile_cascade.empty():
                raise Exception("カスケード分類器の読み込みに失敗しました")
                
        except Exception as e:
            logging.error(f"カスケード分類器の読み込みエラー: {e}")
            # フォールバック: 基本的な顔検出のみ
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            self.smile_cascade = None
    
    def detect_smile(self, image_path: str, min_smile_threshold: float = 30.0, crop_smile: bool = False) -> Tuple[float, int, Optional[np.ndarray], Optional[np.ndarray]]:
        """
        画像から笑顔を検出し、笑顔度を計算
        
        Args:
            image_path: 画像ファイルのパス
            min_smile_threshold: バウンディングボックスを表示する最小笑顔度
            crop_smile: 笑顔部分をクロップするかどうか
            
        Returns:
            Tuple[笑顔度(0-100), 検出された顔の数, 処理済み画像, クロップされた笑顔画像]
        """
        try:
            # 画像を読み込み（警告を抑制）
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                image = cv2.imread(image_path)
            if image is None:
                return 0.0, 0, None, None
            
            # グレースケールに変換
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # 顔を検出
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(30, 30)
            )
            
            if len(faces) == 0:
                return 0.0, 0, image, None
            
            total_smile_score = 0
            processed_image = image.copy()
            cropped_smiles = []
            
            for (x, y, w, h) in faces:
                # 顔の領域を抽出
                face_roi = gray[y:y+h, x:x+w]
                
                # 笑顔検出
                if self.smile_cascade is not None:
                    smiles = self.smile_cascade.detectMultiScale(
                        face_roi,
                        scaleFactor=1.03,  # より厳しいスケール（1.8→1.03）
                        minNeighbors=50,   # より多くの一致が必要（25→50）
                        minSize=(40, 40)   # 特徴サイズを増加（30→40）
                    )
                    
                    # 笑顔領域の後処理（参考コードに基づく）
                    detected_smiles = []
                    for (sx, sy, sw, sh) in smiles:
                        if sw / sh >= 0.8 and sw / sh <= 1.2:  # 比率チェック
                            detected_smiles.append((sx, sy, sw, sh))
                    
                    # 笑顔度を計算（より厳密な判定）
                    smile_score = len(detected_smiles) * 30  # 各笑顔の重みをさらに下げる（40→30）
                    
                    # 顔のサイズに基づく補正（より厳密に）
                    face_area = w * h
                    size_factor = min(face_area / 20000, 1.0)  # 補正をさらに厳密に（15000→20000, 1.5→1.0）
                    smile_score *= size_factor
                    
                    # 笑顔の品質チェック（追加）
                    if len(detected_smiles) > 0:
                        # 複数の笑顔が検出された場合、より厳密に判定
                        if len(detected_smiles) > 1:
                            smile_score *= 0.6  # 複数検出時は重みをさらに下げる（0.8→0.6）
                        
                        # 笑顔のサイズをチェック
                        for (sx, sy, sw, sh) in detected_smiles:
                            smile_area = sw * sh
                            face_area_ratio = smile_area / (w * h)
                            if face_area_ratio < 0.08:  # 笑顔が小さすぎる場合（0.05→0.08）
                                smile_score *= 0.3  # 重みをさらに下げる（0.5→0.3）
                            elif face_area_ratio > 0.25:  # 笑顔が大きすぎる場合（0.3→0.25）
                                smile_score *= 0.5  # 重みを下げる（0.7→0.5）
                    
                    total_smile_score += min(smile_score, 100)
                    
                    # 笑顔度が閾値以上の場合のみバウンディングボックスを表示
                    if smile_score >= min_smile_threshold:
                        # 顔のバウンディングボックスを描画
                        cv2.rectangle(processed_image, (x, y), (x+w, y+h), (255, 0, 0), 2)
                        
                        # 笑顔のバウンディングボックスを描画
                        for (sx, sy, sw, sh) in detected_smiles:
                            cv2.rectangle(processed_image, (x+sx, y+sy), (x+sx+sw, y+sy+sh), (0, 255, 0), 2)
                            
                            # 笑顔部分をクロップ
                            if crop_smile:
                                smile_crop = image[y+sy:y+sy+sh, x+sx:x+sx+sw]
                                if smile_crop.size > 0:  # 有効なサイズの場合
                                    cropped_smiles.append(smile_crop)
                        
                        # 笑顔度を表示
                        cv2.putText(processed_image, f"Smile: {smile_score:.1f}%", 
                                  (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    else:
                        # 笑顔度が低い場合は何も描画しない
                        pass
                        
                else:
                    # 笑顔検出器がない場合は顔の存在だけでスコア（より厳密に）
                    total_smile_score += 15  # スコアを下げる（30→15）
                    # 笑顔度が閾値以上の場合のみバウンディングボックスを表示
                    if 15 >= min_smile_threshold:
                        cv2.rectangle(processed_image, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            # 平均笑顔度を計算
            avg_smile_score = total_smile_score / len(faces)
            
            # クロップされた笑顔画像を結合
            cropped_image = None
            if crop_smile and cropped_smiles:
                cropped_image = self._combine_cropped_smiles(cropped_smiles)
            
            return min(avg_smile_score, 100.0), len(faces), processed_image, cropped_image
            
        except Exception as e:
            logging.error(f"笑顔検出エラー ({image_path}): {e}")
            return 0.0, 0, None, None
    
    def _combine_cropped_smiles(self, cropped_smiles: List[np.ndarray]) -> np.ndarray:
        """
        クロップされた笑顔画像を結合して1つの画像にする
        
        Args:
            cropped_smiles: クロップされた笑顔画像のリスト
            
        Returns:
            結合された画像
        """
        try:
            if not cropped_smiles:
                return None
            
            # すべての画像を同じサイズにリサイズ
            target_size = (200, 200)  # 統一サイズ
            resized_smiles = []
            
            for smile in cropped_smiles:
                if smile.size > 0:
                    resized = cv2.resize(smile, target_size)
                    resized_smiles.append(resized)
            
            if not resized_smiles:
                return None
            
            # 画像を横に並べて結合
            if len(resized_smiles) == 1:
                return resized_smiles[0]
            else:
                # 複数の画像を横に並べる
                combined = np.hstack(resized_smiles)
                return combined
                
        except Exception as e:
            logging.error(f"笑顔画像結合エラー: {e}")
            return None
    
    def analyze_directory(self, directory_path: str) -> List[Tuple[str, float, int]]:
        """
        ディレクトリ内の画像を分析
        
        Args:
            directory_path: 画像ディレクトリのパス
            
        Returns:
            List[Tuple[画像パス, 笑顔度, 顔の数]]
        """
        results = []
        supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
        
        try:
            for filename in os.listdir(directory_path):
                if any(filename.lower().endswith(fmt) for fmt in supported_formats):
                    image_path = os.path.join(directory_path, filename)
                    smile_score, face_count, _ = self.detect_smile(image_path)
                    results.append((image_path, smile_score, face_count))
                    
        except Exception as e:
            logging.error(f"ディレクトリ分析エラー: {e}")
            
        return results 