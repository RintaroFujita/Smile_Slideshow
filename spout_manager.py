#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Spout Manager - Spoutストリーミング機能
SmileSlide用のSpout送信機能を提供

作者: AI Assistant
作成日: 2024
"""

import cv2
import numpy as np
import threading
import time
import logging
import ctypes
import os
import sys
from typing import Optional, Tuple
from ctypes import wintypes

class SpoutManager:
    """Spoutストリーミング管理クラス"""
    
    def __init__(self):
        self.spout_sender = None
        self.spout_initialized = False
        self.stream_name = "SmileSlide"
        self.frame_rate = 30
        self.resolution = (1920, 1080)
        self.is_streaming = False
        self.stream_thread = None
        self.frame_lock = threading.Lock()
        self.mock_mode = False  # モックモードフラグ
        self.spout_lib = None
        
        # Spoutライブラリの初期化を試行
        self._initialize_spout()
    
    def _initialize_spout(self):
        """Spoutライブラリを初期化"""
        try:
            # Spout SDKのDLLを直接読み込み
            spout_dll_paths = [
                "SpoutLibrary.dll",  # 一般的なパス
                "C:\\Program Files\\Spout\\SpoutLibrary.dll",
                "C:\\Program Files (x86)\\Spout\\SpoutLibrary.dll",
                os.path.join(os.path.dirname(__file__), "SpoutLibrary.dll")
            ]
            
            spout_dll = None
            for dll_path in spout_dll_paths:
                try:
                    if os.path.exists(dll_path):
                        spout_dll = ctypes.CDLL(dll_path)
                        logging.info(f"Spout SDK loaded from: {dll_path}")
                        break
                except Exception as e:
                    logging.debug(f"Failed to load Spout from {dll_path}: {e}")
                    continue
            
            if spout_dll is None:
                # システムパスから検索
                try:
                    spout_dll = ctypes.CDLL("SpoutLibrary.dll")
                    logging.info("Spout SDK loaded from system path")
                except Exception as e:
                    logging.warning(f"Spout SDK not found: {e}")
                    logging.warning("Using mock mode for testing.")
                    self.spout_initialized = True
                    self.mock_mode = True
                    return
            
            self.spout_lib = spout_dll
            self._setup_spout_functions()
            self.spout_initialized = True
            logging.info("Spout SDK initialized successfully")
            
        except Exception as e:
            logging.error(f"Failed to initialize Spout: {e}")
            self.spout_initialized = True
            self.mock_mode = True
    
    def _setup_spout_functions(self):
        """Spout関数の設定"""
        if not self.spout_lib:
            return
        
        try:
            # Spout送信者作成関数
            self.spout_lib.CreateSender.argtypes = [ctypes.c_char_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32]
            self.spout_lib.CreateSender.restype = ctypes.c_bool
            
            # Spout送信者破棄関数
            self.spout_lib.ReleaseSender.argtypes = []
            self.spout_lib.ReleaseSender.restype = ctypes.c_bool
            
            # Spoutフレーム送信関数
            self.spout_lib.SendImage.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32]
            self.spout_lib.SendImage.restype = ctypes.c_bool
            
            logging.info("Spout functions setup completed")
            
        except Exception as e:
            logging.error(f"Failed to setup Spout functions: {e}")
            self.mock_mode = True
    
    def start_stream(self, stream_name: str = "SmileSlide", resolution: Tuple[int, int] = (1920, 1080), frame_rate: int = 30):
        """Spoutストリームを開始"""
        if not self.spout_initialized:
            logging.error("Spout not initialized")
            return False
        
        try:
            self.stream_name = stream_name
            self.resolution = resolution
            self.frame_rate = frame_rate
            
            if self.mock_mode:
                # モックモードの場合
                self.is_streaming = True
                logging.info(f"Mock Spout stream started: {self.stream_name}")
                return True
            
            # Spout送信者を作成
            stream_name_bytes = stream_name.encode('utf-8')
            width, height = resolution
            
            success = self.spout_lib.CreateSender(stream_name_bytes, width, height, 0)  # 0 = GL_RGBA
            
            if success:
                self.is_streaming = True
                logging.info(f"Spout stream started: {self.stream_name}")
                logging.info(f"Resolution: {resolution[0]}x{resolution[1]}, Frame Rate: {frame_rate}fps")
                
                # TouchDesigner検出用のログ
                logging.info("🎯 TouchDesignerで検出するには:")
                logging.info("   - Spout In TOPのSource Nameに 'SmileSlide' を入力")
                logging.info("   - または、Spout Sender Listで確認")
                
                return True
            else:
                logging.error("Failed to create Spout sender")
                return False
            
        except Exception as e:
            logging.error(f"Failed to start Spout stream: {e}")
            return False
    
    def stop_stream(self):
        """Spoutストリームを停止"""
        if not self.spout_initialized:
            return
        
        try:
            self.is_streaming = False
            
            if not self.mock_mode and self.spout_lib:
                # Spout送信者を破棄
                self.spout_lib.ReleaseSender()
            
            if self.mock_mode:
                logging.info("Mock Spout stream stopped")
            else:
                logging.info("Spout stream stopped")
            
        except Exception as e:
            logging.error(f"Error stopping Spout stream: {e}")
    
    def send_frame(self, image: np.ndarray):
        """画像フレームをSpoutに送信"""
        if not self.spout_initialized or not self.is_streaming:
            return False
        
        try:
            with self.frame_lock:
                # 画像をリサイズ
                resized_image = cv2.resize(image, self.resolution)
                
                if self.mock_mode:
                    # モックモードの場合、ログのみ出力
                    logging.debug(f"Mock Spout frame sent: {resized_image.shape}")
                    return True
                
                # BGRからRGBAに変換（SpoutはRGBAを好む）
                rgba_image = cv2.cvtColor(resized_image, cv2.COLOR_BGR2RGBA)
                
                # Spoutフレームを送信
                self._send_spout_frame(rgba_image)
                
                return True
                
        except Exception as e:
            logging.error(f"Error sending frame to Spout: {e}")
            return False
    
    def _send_spout_frame(self, rgba_image: np.ndarray):
        """Spoutフレームを送信"""
        try:
            if not self.spout_lib:
                return
            
            # 画像データを準備
            height, width = rgba_image.shape[:2]
            data_ptr = rgba_image.ctypes.data_as(ctypes.c_void_p)
            
            # Spoutフレームを送信
            success = self.spout_lib.SendImage(data_ptr, width, height, 0)  # 0 = GL_RGBA
            
            if not success:
                logging.warning("Failed to send Spout frame")
            
        except Exception as e:
            logging.error(f"Error in _send_spout_frame: {e}")
    
    def is_available(self) -> bool:
        """Spout機能が利用可能かどうかを確認"""
        return self.spout_initialized
    
    def get_status(self) -> str:
        """Spout状態を取得"""
        if not self.spout_initialized:
            return "Spout: Not Available"
        elif self.mock_mode:
            if self.is_streaming:
                return f"Spout: Mock Streaming as '{self.stream_name}'"
            else:
                return "Spout: Mock Mode Ready"
        elif self.is_streaming:
            return f"Spout: Streaming as '{self.stream_name}'"
        else:
            return "Spout: Ready"
    
    def is_mock_mode(self) -> bool:
        """モックモードかどうかを確認"""
        return self.mock_mode
    
    def __del__(self):
        """デストラクタ"""
        self.stop_stream() 