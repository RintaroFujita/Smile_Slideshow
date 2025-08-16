#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NDI Manager - NDIストリーミング機能
SmileSlide用のNDI送信機能を提供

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

class NDIManager:
    """NDIストリーミング管理クラス"""
    
    def __init__(self):
        self.ndi_sender = None
        self.ndi_initialized = False
        self.stream_name = "SmileSlide"
        self.frame_rate = 30
        self.resolution = (1920, 1080)
        self.is_streaming = False
        self.stream_thread = None
        self.frame_queue = []
        self.frame_lock = threading.Lock()
        self.mock_mode = False  # モックモードフラグ
        self.ndi_lib = None
        
        # NDIライブラリの初期化を試行
        self._initialize_ndi()
    
    def _initialize_ndi(self):
        """NDIライブラリを初期化"""
        try:
            # NDI SDKのDLLを直接読み込み
            ndi_dll_paths = [
                "Processing.NDI.Lib.x64.dll",  # 一般的なパス
                "C:\\Program Files\\NDI\\NDI 5 Runtime\\v5\\lib\\x64\\Processing.NDI.Lib.x64.dll",
                "C:\\Program Files\\NDI\\NDI 4 Runtime\\v4\\lib\\x64\\Processing.NDI.Lib.x64.dll",
                "C:\\Program Files\\NDI\\NDI 3 Runtime\\v3\\lib\\x64\\Processing.NDI.Lib.x64.dll",
                os.path.join(os.path.dirname(__file__), "Processing.NDI.Lib.x64.dll")
            ]
            
            ndi_dll = None
            for dll_path in ndi_dll_paths:
                try:
                    if os.path.exists(dll_path):
                        ndi_dll = ctypes.CDLL(dll_path)
                        logging.info(f"NDI SDK loaded from: {dll_path}")
                        break
                except Exception as e:
                    logging.debug(f"Failed to load NDI from {dll_path}: {e}")
                    continue
            
            if ndi_dll is None:
                # システムパスから検索
                try:
                    ndi_dll = ctypes.CDLL("Processing.NDI.Lib.x64.dll")
                    logging.info("NDI SDK loaded from system path")
                except Exception as e:
                    logging.warning(f"NDI SDK not found: {e}")
                    logging.warning("Using mock mode for testing.")
                    self.ndi_initialized = True
                    self.mock_mode = True
                    return
            
            self.ndi_lib = ndi_dll
            self._setup_ndi_functions()
            self.ndi_initialized = True
            logging.info("NDI SDK initialized successfully")
            
            # NDI設定を最適化（TouchDesigner検出用）
            self._optimize_ndi_settings()
            
        except Exception as e:
            logging.error(f"Failed to initialize NDI: {e}")
            self.ndi_initialized = True
            self.mock_mode = True
    
    def _optimize_ndi_settings(self):
        """NDI設定を最適化（TouchDesigner検出用）"""
        try:
            # NDI設定を最適化するための関数があれば呼び出し
            if hasattr(self.ndi_lib, 'NDIlib_initialize'):
                # NDI初期化設定
                self.ndi_lib.NDIlib_initialize()
                logging.info("NDI settings optimized for TouchDesigner")
            
            # 環境変数を設定してNDI検出を改善
            os.environ['NDI_RUNTIME_DIR'] = os.getcwd()
            os.environ['NDI_DISCOVERY_IP'] = '127.0.0.1'
            
            logging.info("NDI environment variables set for better discovery")
            
        except Exception as e:
            logging.warning(f"Failed to optimize NDI settings: {e}")
    
    def _setup_ndi_functions(self):
        """NDI関数の設定"""
        if not self.ndi_lib:
            return
        
        try:
            # NDI送信者作成関数
            self.ndi_lib.NDIlib_send_create.argtypes = [ctypes.c_char_p]
            self.ndi_lib.NDIlib_send_create.restype = ctypes.c_void_p
            
            # NDI送信者破棄関数
            self.ndi_lib.NDIlib_send_destroy.argtypes = [ctypes.c_void_p]
            self.ndi_lib.NDIlib_send_destroy.restype = None
            
            # NDIビデオフレーム送信関数
            self.ndi_lib.NDIlib_util_send_send_video_v2.argtypes = [
                ctypes.c_void_p,  # p_instance
                ctypes.c_uint32,  # xres
                ctypes.c_uint32,  # yres
                ctypes.c_uint32,  # FourCC
                ctypes.c_uint32,  # frame_rate_N
                ctypes.c_uint32,  # frame_rate_D
                ctypes.c_void_p,  # p_data
                ctypes.c_uint32,  # line_stride_in_bytes
                ctypes.c_uint32,  # metadata
                ctypes.c_uint64   # timestamp_ns
            ]
            self.ndi_lib.NDIlib_util_send_send_video_v2.restype = None
            
            logging.info("NDI functions setup completed")
            
        except Exception as e:
            logging.error(f"Failed to setup NDI functions: {e}")
            self.mock_mode = True
    
    def start_stream(self, stream_name: str = "SmileSlide", resolution: Tuple[int, int] = (1920, 1080), frame_rate: int = 30):
        """NDIストリームを開始"""
        if not self.ndi_initialized:
            logging.error("NDI not initialized")
            return False
        
        try:
            self.stream_name = stream_name
            self.resolution = resolution
            self.frame_rate = frame_rate
            
            if self.mock_mode:
                # モックモードの場合
                self.is_streaming = True
                logging.info(f"Mock NDI stream started: {self.stream_name}")
                return True
            
            # NDI送信者を作成（TouchDesigner検出用の設定）
            stream_name_bytes = stream_name.encode('utf-8')
            
            # NDI送信設定を最適化
            if hasattr(self.ndi_lib, 'NDIlib_send_create_v2'):
                # より詳細な設定が可能なv2関数を使用
                self.ndi_sender = self.ndi_lib.NDIlib_send_create_v2(stream_name_bytes)
            else:
                # 標準の送信者作成関数を使用
                self.ndi_sender = self.ndi_lib.NDIlib_send_create(stream_name_bytes)
            
            if self.ndi_sender:
                self.is_streaming = True
                logging.info(f"NDI stream started: {self.stream_name}")
                logging.info(f"Resolution: {resolution[0]}x{resolution[1]}, Frame Rate: {frame_rate}fps")
                
                # TouchDesigner検出用のログ
                logging.info("🎯 TouchDesignerで検出するには:")
                logging.info("   - NDI IN TOPのSource Nameに 'SmileSlide' を入力")
                logging.info("   - ExtraSearchIPsに '127.0.0.1' を追加")
                logging.info("   - または、NDI Studio Monitorで確認")
                
                return True
            else:
                logging.error("Failed to create NDI sender")
                return False
            
        except Exception as e:
            logging.error(f"Failed to start NDI stream: {e}")
            return False
    
    def stop_stream(self):
        """NDIストリームを停止"""
        if not self.ndi_initialized:
            return
        
        try:
            self.is_streaming = False
            
            if not self.mock_mode and self.ndi_sender:
                # NDI送信者を破棄
                self.ndi_lib.NDIlib_send_destroy(self.ndi_sender)
                self.ndi_sender = None
            
            if self.mock_mode:
                logging.info("Mock NDI stream stopped")
            else:
                logging.info("NDI stream stopped")
            
        except Exception as e:
            logging.error(f"Error stopping NDI stream: {e}")
    
    def send_frame(self, image: np.ndarray):
        """画像フレームをNDIに送信"""
        if not self.ndi_initialized or not self.is_streaming:
            return False
        
        try:
            with self.frame_lock:
                # 画像をリサイズ
                resized_image = cv2.resize(image, self.resolution)
                
                if self.mock_mode:
                    # モックモードの場合、ログのみ出力
                    logging.debug(f"Mock NDI frame sent: {resized_image.shape}")
                    return True
                
                # BGRからBGRAに変換（NDIはBGRAを好む）
                bgra_image = cv2.cvtColor(resized_image, cv2.COLOR_BGR2BGRA)
                
                # NDIフレームを送信
                self._send_ndi_frame(bgra_image)
                
                return True
                
        except Exception as e:
            logging.error(f"Error sending frame to NDI: {e}")
            return False
    
    def _send_ndi_frame(self, bgra_image: np.ndarray):
        """NDIフレームを送信"""
        try:
            if not self.ndi_sender or not self.ndi_lib:
                return
            
            # 画像データを準備
            height, width = bgra_image.shape[:2]
            data_ptr = bgra_image.ctypes.data_as(ctypes.c_void_p)
            line_stride = width * 4  # BGRA = 4 bytes per pixel
            
            # NDI FourCC: BGRA
            FOURCC_BGRA = 0x41524742
            
            # 現在のタイムスタンプ（ナノ秒）
            timestamp_ns = int(time.time() * 1000000000)
            
            # NDIフレームを送信
            self.ndi_lib.NDIlib_util_send_send_video_v2(
                self.ndi_sender,           # p_instance
                width,                     # xres
                height,                    # yres
                FOURCC_BGRA,              # FourCC
                self.frame_rate,          # frame_rate_N
                1,                        # frame_rate_D
                data_ptr,                 # p_data
                line_stride,              # line_stride_in_bytes
                0,                        # metadata
                timestamp_ns              # timestamp_ns
            )
            
        except Exception as e:
            logging.error(f"Error in _send_ndi_frame: {e}")
    
    def is_available(self) -> bool:
        """NDI機能が利用可能かどうかを確認"""
        return self.ndi_initialized
    
    def get_status(self) -> str:
        """NDI状態を取得"""
        if not self.ndi_initialized:
            return "NDI: Not Available"
        elif self.mock_mode:
            if self.is_streaming:
                return f"NDI: Mock Streaming as '{self.stream_name}'"
            else:
                return "NDI: Mock Mode Ready"
        elif self.is_streaming:
            return f"NDI: Streaming as '{self.stream_name}'"
        else:
            return "NDI: Ready"
    
    def is_mock_mode(self) -> bool:
        """モックモードかどうかを確認"""
        return self.mock_mode
    
    def __del__(self):
        """デストラクタ"""
        self.stop_stream() 