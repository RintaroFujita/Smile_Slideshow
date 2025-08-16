#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Streaming Manager - マルチプロトコルストリーミング機能
SmileSlide用の複数ストリーミングプロトコル対応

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
import platform
from typing import Optional, Tuple, Dict, List
from ctypes import wintypes
import struct

class StreamingManager:
    """マルチプロトコルストリーミング管理クラス"""
    
    def __init__(self):
        self.stream_name = "SmileSlide"
        self.frame_rate = 30
        self.resolution = (1920, 1080)
        self.is_streaming = False
        self.frame_lock = threading.Lock()
        
        # プロトコル別の状態管理
        self.protocols = {
            'spout': {'enabled': False, 'manager': None, 'available': False},
            'syphon': {'enabled': False, 'manager': None, 'available': False},
            'directshow': {'enabled': False, 'manager': None, 'available': False},
            'shared_memory': {'enabled': False, 'manager': None, 'available': False}
        }
        
        # 利用可能なプロトコルを初期化
        self._initialize_protocols()
    
    def _initialize_protocols(self):
        """利用可能なプロトコルを初期化"""
        logging.info("Initializing streaming protocols...")
        
        # Spoutプロトコルの初期化
        self._init_spout()
        
        # Syphon互換プロトコルの初期化（Windows用）
        self._init_syphon_windows()
        
        # DirectShowプロトコルの初期化
        self._init_directshow()
        
        # 共有メモリプロトコルの初期化
        self._init_shared_memory()
        
        # 利用可能なプロトコルをログ出力
        available_protocols = [name for name, data in self.protocols.items() if data['available']]
        if available_protocols:
            logging.info(f"Available protocols: {', '.join(available_protocols)}")
        else:
            logging.warning("No streaming protocols available. Using mock mode.")
    
    def _init_spout(self):
        """Spoutプロトコルの初期化"""
        try:
            # Spout SDKのDLLを検索
            spout_dll_paths = [
                "SpoutLibrary.dll",
                "C:\\Program Files\\Spout\\SpoutLibrary.dll",
                "C:\\Program Files (x86)\\Spout\\SpoutLibrary.dll",
                os.path.join(os.path.dirname(__file__), "SpoutLibrary.dll")
            ]
            
            spout_dll = None
            for dll_path in spout_dll_paths:
                if os.path.exists(dll_path):
                    try:
                        spout_dll = ctypes.CDLL(dll_path)
                        logging.info(f"Spout SDK loaded from: {dll_path}")
                        break
                    except Exception as e:
                        logging.debug(f"Failed to load Spout from {dll_path}: {e}")
                        continue
            
            if spout_dll is None:
                try:
                    spout_dll = ctypes.CDLL("SpoutLibrary.dll")
                    logging.info("Spout SDK loaded from system path")
                except Exception as e:
                    logging.warning(f"Spout SDK not found: {e}")
                    return
            
            # Spout関数の設定
            spout_dll.CreateSender.argtypes = [ctypes.c_char_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32]
            spout_dll.CreateSender.restype = ctypes.c_bool
            spout_dll.ReleaseSender.argtypes = []
            spout_dll.ReleaseSender.restype = ctypes.c_bool
            spout_dll.SendImage.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32]
            spout_dll.SendImage.restype = ctypes.c_bool
            
            self.protocols['spout']['manager'] = spout_dll
            self.protocols['spout']['available'] = True
            logging.info("Spout protocol initialized successfully")
            
        except Exception as e:
            logging.error(f"Failed to initialize Spout: {e}")
    
    def _init_syphon_windows(self):
        """Windows用Syphon互換プロトコルの初期化"""
        try:
            # Windows用のSyphon互換ライブラリを検索
            syphon_dll_paths = [
                "SyphonServer.dll",
                "C:\\Program Files\\Syphon\\SyphonServer.dll",
                os.path.join(os.path.dirname(__file__), "SyphonServer.dll")
            ]
            
            syphon_dll = None
            for dll_path in syphon_dll_paths:
                if os.path.exists(dll_path):
                    try:
                        syphon_dll = ctypes.CDLL(dll_path)
                        logging.info(f"Syphon SDK loaded from: {dll_path}")
                        break
                    except Exception as e:
                        logging.debug(f"Failed to load Syphon from {dll_path}: {e}")
                        continue
            
            if syphon_dll is None:
                try:
                    syphon_dll = ctypes.CDLL("SyphonServer.dll")
                    logging.info("Syphon SDK loaded from system path")
                except Exception as e:
                    logging.warning(f"Syphon SDK not found: {e}")
                    return
            
            # Syphon関数の設定
            syphon_dll.CreateServer.argtypes = [ctypes.c_char_p, ctypes.c_uint32, ctypes.c_uint32]
            syphon_dll.CreateServer.restype = ctypes.c_bool
            syphon_dll.DestroyServer.argtypes = []
            syphon_dll.DestroyServer.restype = ctypes.c_bool
            syphon_dll.PublishFrame.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32]
            syphon_dll.PublishFrame.restype = ctypes.c_bool
            
            self.protocols['syphon']['manager'] = syphon_dll
            self.protocols['syphon']['available'] = True
            logging.info("Syphon protocol initialized successfully")
            
        except Exception as e:
            logging.error(f"Failed to initialize Syphon: {e}")
    
    def _init_directshow(self):
        """DirectShowプロトコルの初期化"""
        try:
            # DirectShow用のライブラリを検索
            dshow_dll_paths = [
                "DirectShowStream.dll",
                "C:\\Program Files\\DirectShow\\DirectShowStream.dll",
                os.path.join(os.path.dirname(__file__), "DirectShowStream.dll")
            ]
            
            dshow_dll = None
            for dll_path in dshow_dll_paths:
                if os.path.exists(dll_path):
                    try:
                        dshow_dll = ctypes.CDLL(dll_path)
                        logging.info(f"DirectShow SDK loaded from: {dll_path}")
                        break
                    except Exception as e:
                        logging.debug(f"Failed to load DirectShow from {dll_path}: {e}")
                        continue
            
            if dshow_dll is None:
                try:
                    dshow_dll = ctypes.CDLL("DirectShowStream.dll")
                    logging.info("DirectShow SDK loaded from system path")
                except Exception as e:
                    logging.warning(f"DirectShow SDK not found: {e}")
                    return
            
            # DirectShow関数の設定
            dshow_dll.CreateStream.argtypes = [ctypes.c_char_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32]
            dshow_dll.CreateStream.restype = ctypes.c_bool
            dshow_dll.DestroyStream.argtypes = []
            dshow_dll.DestroyStream.restype = ctypes.c_bool
            dshow_dll.SendFrame.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32]
            dshow_dll.SendFrame.restype = ctypes.c_bool
            
            self.protocols['directshow']['manager'] = dshow_dll
            self.protocols['directshow']['available'] = True
            logging.info("DirectShow protocol initialized successfully")
            
        except Exception as e:
            logging.error(f"Failed to initialize DirectShow: {e}")
    
    def _init_shared_memory(self):
        """共有メモリプロトコルの初期化"""
        try:
            # Windows共有メモリを使用した独自プロトコル
            self.protocols['shared_memory']['manager'] = self._create_shared_memory_manager()
            self.protocols['shared_memory']['available'] = True
            logging.info("Shared Memory protocol initialized successfully")
            
        except Exception as e:
            logging.error(f"Failed to initialize Shared Memory: {e}")
            # エラーが発生した場合はモックモードで初期化
            self.protocols['shared_memory']['manager'] = self._create_mock_shared_memory_manager()
            self.protocols['shared_memory']['available'] = True
            logging.info("Shared Memory protocol initialized in mock mode")
    
    def _create_mock_shared_memory_manager(self):
        """モック共有メモリマネージャーを作成"""
        class MockSharedMemoryManager:
            def __init__(self):
                self.is_streaming = False
                self.mock_mode = True
            
            def create_stream(self, name, width, height, fps):
                try:
                    self.is_streaming = True
                    logging.info(f"Mock shared memory stream created: {name} ({width}x{height})")
                    return True
                except Exception as e:
                    logging.error(f"Failed to create mock shared memory stream: {e}")
                    return False
            
            def destroy_stream(self):
                try:
                    self.is_streaming = False
                    logging.info("Mock shared memory stream destroyed")
                    return True
                except Exception as e:
                    logging.error(f"Failed to destroy mock shared memory stream: {e}")
                    return False
            
            def send_frame(self, image_data, width, height):
                try:
                    if not self.is_streaming:
                        return False
                    
                    # モックモードではログのみ出力
                    logging.debug(f"Mock shared memory frame sent: {width}x{height}, {len(image_data)} bytes")
                    return True
                    
                except Exception as e:
                    logging.error(f"Failed to send mock shared memory frame: {e}")
                    return False
        
        return MockSharedMemoryManager()
    
    def _create_shared_memory_manager(self):
        """共有メモリマネージャーを作成"""
        try:
            # Windows APIを直接使用
            import ctypes
            from ctypes import wintypes
            
            # Windows API定数
            PAGE_READWRITE = 0x04
            FILE_MAP_WRITE = 0x0002
            FILE_MAP_READ = 0x0004
            INVALID_HANDLE_VALUE = -1
            SYNCHRONIZE = 0x00100000
            INFINITE = 0xFFFFFFFF
            
            # Windows API関数
            kernel32 = ctypes.windll.kernel32
            
            class SharedMemoryManager:
                def __init__(self):
                    self.shared_memory = None
                    self.mutex = None
                    self.event = None
                    self.is_streaming = False
                
                def create_stream(self, name, width, height, fps):
                    try:
                        # 共有メモリ名
                        mem_name = f"Global\\SmileSlide_{name}"
                        mutex_name = f"Global\\SmileSlide_{name}_Mutex"
                        event_name = f"Global\\SmileSlide_{name}_Event"
                        
                        # 共有メモリサイズ（RGBA画像 + ヘッダー）
                        mem_size = width * height * 4 + 1024
                        
                        # 共有メモリを作成
                        self.shared_memory = kernel32.CreateFileMappingW(
                            INVALID_HANDLE_VALUE,
                            None,
                            PAGE_READWRITE,
                            0,
                            mem_size,
                            mem_name
                        )
                        
                        if not self.shared_memory:
                            raise Exception("Failed to create shared memory")
                        
                        # ミューテックスを作成
                        self.mutex = kernel32.CreateMutexW(None, False, mutex_name)
                        
                        if not self.mutex:
                            raise Exception("Failed to create mutex")
                        
                        # イベントを作成
                        self.event = kernel32.CreateEventW(None, False, False, event_name)
                        
                        if not self.event:
                            raise Exception("Failed to create event")
                        
                        self.is_streaming = True
                        logging.info(f"Shared memory stream created: {name} ({width}x{height})")
                        return True
                        
                    except Exception as e:
                        logging.error(f"Failed to create shared memory: {e}")
                        return False
                
                def destroy_stream(self):
                    try:
                        self.is_streaming = False
                        
                        if self.shared_memory:
                            kernel32.CloseHandle(self.shared_memory)
                        if self.mutex:
                            kernel32.CloseHandle(self.mutex)
                        if self.event:
                            kernel32.CloseHandle(self.event)
                        
                        logging.info("Shared memory stream destroyed")
                        return True
                    except Exception as e:
                        logging.error(f"Failed to destroy shared memory: {e}")
                        return False
                
                def send_frame(self, image_data, width, height):
                    try:
                        if not self.is_streaming or not self.shared_memory:
                            return False
                        
                        # ミューテックスでロック
                        result = kernel32.WaitForSingleObject(self.mutex, INFINITE)
                        if result != 0:  # WAIT_OBJECT_0
                            return False
                        
                        # 共有メモリにマップ
                        view = kernel32.MapViewOfFile(
                            self.shared_memory,
                            FILE_MAP_WRITE,
                            0,
                            0,
                            width * height * 4 + 1024
                        )
                        
                        if not view:
                            kernel32.ReleaseMutex(self.mutex)
                            return False
                        
                        # ヘッダー情報を書き込み
                        header = struct.pack('IIII', width, height, int(time.time() * 1000), 0)
                        ctypes.memmove(view, header, len(header))
                        
                        # 画像データを書き込み
                        image_ptr = view + len(header)
                        ctypes.memmove(image_ptr, image_data, len(image_data))
                        
                        # ビューをアンマップ
                        kernel32.UnmapViewOfFile(view)
                        
                        # ミューテックスをアンロック
                        kernel32.ReleaseMutex(self.mutex)
                        
                        # イベントをシグナル
                        kernel32.SetEvent(self.event)
                        
                        return True
                        
                    except Exception as e:
                        logging.error(f"Failed to send frame via shared memory: {e}")
                        return False
            
            return SharedMemoryManager()
            
        except ImportError as e:
            logging.error(f"ctypes not available: {e}")
            return self._create_mock_shared_memory_manager()
        except Exception as e:
            logging.error(f"Failed to create shared memory manager: {e}")
            return self._create_mock_shared_memory_manager()
    
    def enable_protocol(self, protocol_name: str):
        """プロトコルを有効化"""
        if protocol_name in self.protocols and self.protocols[protocol_name]['available']:
            self.protocols[protocol_name]['enabled'] = True
            logging.info(f"Enabled {protocol_name} protocol")
            return True
        else:
            logging.warning(f"Protocol {protocol_name} is not available")
            return False
    
    def disable_protocol(self, protocol_name: str):
        """プロトコルを無効化"""
        if protocol_name in self.protocols:
            self.protocols[protocol_name]['enabled'] = False
            logging.info(f"Disabled {protocol_name} protocol")
    
    def start_stream(self, stream_name: str = "SmileSlide", resolution: Tuple[int, int] = (1920, 1080), frame_rate: int = 30):
        """ストリームを開始"""
        self.stream_name = stream_name
        self.resolution = resolution
        self.frame_rate = frame_rate
        
        success_count = 0
        
        # 有効なプロトコルでストリームを開始
        for protocol_name, protocol_data in self.protocols.items():
            if protocol_data['enabled'] and protocol_data['available']:
                try:
                    if self._start_protocol_stream(protocol_name, stream_name, resolution, frame_rate):
                        success_count += 1
                        logging.info(f"Started {protocol_name} stream")
                except Exception as e:
                    logging.error(f"Failed to start {protocol_name} stream: {e}")
        
        if success_count > 0:
            self.is_streaming = True
            logging.info(f"Started streaming with {success_count} protocol(s)")
            return True
        else:
            logging.error("Failed to start any streaming protocol")
            return False
    
    def _start_protocol_stream(self, protocol_name: str, stream_name: str, resolution: Tuple[int, int], frame_rate: int):
        """プロトコル別のストリーム開始"""
        protocol_data = self.protocols[protocol_name]
        manager = protocol_data['manager']
        
        if protocol_name == 'spout':
            stream_name_bytes = stream_name.encode('utf-8')
            width, height = resolution
            return manager.CreateSender(stream_name_bytes, width, height, 0)
        
        elif protocol_name == 'syphon':
            stream_name_bytes = stream_name.encode('utf-8')
            width, height = resolution
            return manager.CreateServer(stream_name_bytes, width, height)
        
        elif protocol_name == 'directshow':
            stream_name_bytes = stream_name.encode('utf-8')
            width, height = resolution
            return manager.CreateStream(stream_name_bytes, width, height, frame_rate)
        
        elif protocol_name == 'shared_memory':
            width, height = resolution
            return manager.create_stream(stream_name, width, height, frame_rate)
        
        return False
    
    def stop_stream(self):
        """ストリームを停止"""
        if not self.is_streaming:
            return
        
        # 有効なプロトコルでストリームを停止
        for protocol_name, protocol_data in self.protocols.items():
            if protocol_data['enabled'] and protocol_data['available']:
                try:
                    self._stop_protocol_stream(protocol_name)
                    logging.info(f"Stopped {protocol_name} stream")
                except Exception as e:
                    logging.error(f"Failed to stop {protocol_name} stream: {e}")
        
        self.is_streaming = False
        logging.info("Stopped all streaming protocols")
    
    def _stop_protocol_stream(self, protocol_name: str):
        """プロトコル別のストリーム停止"""
        protocol_data = self.protocols[protocol_name]
        manager = protocol_data['manager']
        
        if protocol_name == 'spout':
            return manager.ReleaseSender()
        
        elif protocol_name == 'syphon':
            return manager.DestroyServer()
        
        elif protocol_name == 'directshow':
            return manager.DestroyStream()
        
        elif protocol_name == 'shared_memory':
            return manager.destroy_stream()
        
        return False
    
    def send_frame(self, image: np.ndarray):
        """画像フレームを送信"""
        if not self.is_streaming:
            return False
        
        success_count = 0
        
        with self.frame_lock:
            # 画像をリサイズ
            resized_image = cv2.resize(image, self.resolution)
            
            # 有効なプロトコルでフレームを送信
            for protocol_name, protocol_data in self.protocols.items():
                if protocol_data['enabled'] and protocol_data['available']:
                    try:
                        if self._send_protocol_frame(protocol_name, resized_image):
                            success_count += 1
                    except Exception as e:
                        logging.error(f"Failed to send frame via {protocol_name}: {e}")
        
        return success_count > 0
    
    def _send_protocol_frame(self, protocol_name: str, image: np.ndarray):
        """プロトコル別のフレーム送信"""
        protocol_data = self.protocols[protocol_name]
        manager = protocol_data['manager']
        
        if protocol_name == 'spout':
            # BGRからRGBAに変換
            rgba_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGBA)
            height, width = rgba_image.shape[:2]
            data_ptr = rgba_image.ctypes.data_as(ctypes.c_void_p)
            return manager.SendImage(data_ptr, width, height, 0)
        
        elif protocol_name == 'syphon':
            # BGRからRGBAに変換
            rgba_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGBA)
            height, width = rgba_image.shape[:2]
            data_ptr = rgba_image.ctypes.data_as(ctypes.c_void_p)
            return manager.PublishFrame(data_ptr, width, height)
        
        elif protocol_name == 'directshow':
            # BGRからRGBに変換
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            height, width = rgb_image.shape[:2]
            data_ptr = rgb_image.ctypes.data_as(ctypes.c_void_p)
            return manager.SendFrame(data_ptr, width, height)
        
        elif protocol_name == 'shared_memory':
            # BGRからRGBAに変換
            rgba_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGBA)
            height, width = rgba_image.shape[:2]
            image_data = rgba_image.tobytes()
            return manager.send_frame(image_data, width, height)
        
        return False
    
    def get_available_protocols(self) -> List[str]:
        """利用可能なプロトコルのリストを取得"""
        return [name for name, data in self.protocols.items() if data['available']]
    
    def get_enabled_protocols(self) -> List[str]:
        """有効なプロトコルのリストを取得"""
        return [name for name, data in self.protocols.items() if data['enabled'] and data['available']]
    
    def get_status(self) -> str:
        """ストリーミング状態を取得"""
        if not self.is_streaming:
            enabled_protocols = self.get_enabled_protocols()
            if enabled_protocols:
                return f"Streaming: Ready ({', '.join(enabled_protocols)})"
            else:
                return "Streaming: No protocols enabled"
        else:
            enabled_protocols = self.get_enabled_protocols()
            return f"Streaming: Active as '{self.stream_name}' ({', '.join(enabled_protocols)})"
    
    def __del__(self):
        """デストラクタ"""
        self.stop_stream() 