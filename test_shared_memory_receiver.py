#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shared Memory Receiver - 共有メモリプロトコル受信テスト
SmileSlideの共有メモリストリーミングを受信するテストスクリプト

作者: AI Assistant
作成日: 2024
"""

import cv2
import numpy as np
import time
import struct
import logging
import win32api
import win32con
import win32file
from datetime import datetime

class SharedMemoryReceiver:
    """共有メモリ受信クラス"""
    
    def __init__(self, stream_name="SmileSlide"):
        self.stream_name = stream_name
        self.shared_memory = None
        self.mutex = None
        self.event = None
        self.is_receiving = False
        
        # 共有メモリ名
        self.mem_name = f"Global\\SmileSlide_{stream_name}"
        self.mutex_name = f"Global\\SmileSlide_{stream_name}_Mutex"
        self.event_name = f"Global\\SmileSlide_{stream_name}_Event"
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def start_receiving(self):
        """受信を開始"""
        try:
            # Windows APIを直接使用
            import ctypes
            from ctypes import wintypes
            
            # Windows API定数
            FILE_MAP_READ = 0x0004
            SYNCHRONIZE = 0x00100000
            INFINITE = 0xFFFFFFFF
            WAIT_OBJECT_0 = 0
            
            # Windows API関数
            kernel32 = ctypes.windll.kernel32
            
            # 共有メモリを開く
            self.shared_memory = kernel32.OpenFileMappingW(
                FILE_MAP_READ,
                False,
                self.mem_name
            )
            
            if not self.shared_memory:
                self.logger.error(f"Failed to open shared memory: {self.mem_name}")
                self.logger.info("Switching to mock mode")
                return self._start_mock_receiving()
            
            # ミューテックスを開く
            self.mutex = kernel32.OpenMutexW(SYNCHRONIZE, False, self.mutex_name)
            
            if not self.mutex:
                self.logger.error(f"Failed to open mutex: {self.mutex_name}")
                self.logger.info("Switching to mock mode")
                return self._start_mock_receiving()
            
            # イベントを開く
            self.event = kernel32.OpenEventW(SYNCHRONIZE, False, self.event_name)
            
            if not self.event:
                self.logger.error(f"Failed to open event: {self.event_name}")
                self.logger.info("Switching to mock mode")
                return self._start_mock_receiving()
            
            self.is_receiving = True
            self.logger.info(f"Started receiving from shared memory: {self.mem_name}")
            return True
            
        except ImportError as e:
            self.logger.error(f"ctypes not available: {e}")
            self.logger.info("Switching to mock mode")
            return self._start_mock_receiving()
        except Exception as e:
            self.logger.error(f"Failed to start receiving: {e}")
            self.logger.info("Switching to mock mode")
            return self._start_mock_receiving()
    
    def _start_mock_receiving(self):
        """モック受信を開始"""
        self.is_receiving = True
        self.mock_mode = True
        self.logger.info("Started mock shared memory receiver")
        return True
    
    def stop_receiving(self):
        """受信を停止"""
        self.is_receiving = False
        
        try:
            if hasattr(self, 'mock_mode') and self.mock_mode:
                self.logger.info("Mock receiver stopped")
                return
            
            # Windows API関数
            kernel32 = ctypes.windll.kernel32
            
            if self.shared_memory:
                kernel32.CloseHandle(self.shared_memory)
            if self.mutex:
                kernel32.CloseHandle(self.mutex)
            if self.event:
                kernel32.CloseHandle(self.event)
            
            self.logger.info("Stopped receiving")
            
        except Exception as e:
            self.logger.error(f"Error stopping receiver: {e}")
    
    def receive_frame(self):
        """フレームを受信"""
        try:
            if not self.is_receiving:
                return None
            
            # モックモードの場合
            if hasattr(self, 'mock_mode') and self.mock_mode:
                # モックフレームを生成
                time.sleep(0.1)  # 少し待機
                mock_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
                mock_timestamp = int(time.time() * 1000)
                return mock_image, mock_timestamp
            
            if not self.shared_memory:
                return None
            
            # Windows API定数
            FILE_MAP_READ = 0x0004
            INFINITE = 0xFFFFFFFF
            WAIT_OBJECT_0 = 0
            
            # Windows API関数
            kernel32 = ctypes.windll.kernel32
            
            # イベントを待機
            result = kernel32.WaitForSingleObject(self.event, 1000)  # 1秒タイムアウト
            if result != WAIT_OBJECT_0:
                return None
            
            # ミューテックスでロック
            result = kernel32.WaitForSingleObject(self.mutex, INFINITE)
            if result != WAIT_OBJECT_0:
                return None
            
            # 共有メモリから読み取り
            view = kernel32.MapViewOfFile(
                self.shared_memory,
                FILE_MAP_READ,
                0,
                0,
                0  # 全体を読み取り
            )
            
            if not view:
                kernel32.ReleaseMutex(self.mutex)
                return None
            
            # ヘッダー情報を読み取り
            header_size = 16  # 4つのuint32
            header_data = ctypes.string_at(view, header_size)
            width, height, timestamp, flags = struct.unpack('IIII', header_data)
            
            # 画像データを読み取り
            image_size = width * height * 4  # RGBA
            image_data = ctypes.string_at(view + header_size, image_size)
            
            # ビューをアンマップ
            kernel32.UnmapViewOfFile(view)
            
            # ミューテックスをアンロック
            kernel32.ReleaseMutex(self.mutex)
            
            # 画像データをnumpy配列に変換
            image_array = np.frombuffer(image_data, dtype=np.uint8)
            image_array = image_array.reshape((height, width, 4))
            
            # RGBAからBGRに変換（OpenCV形式）
            bgr_image = cv2.cvtColor(image_array, cv2.COLOR_RGBA2BGR)
            
            return bgr_image, timestamp
            
        except Exception as e:
            self.logger.error(f"Error receiving frame: {e}")
            return None
    
    def run_receiver(self):
        """受信ループを実行"""
        if not self.start_receiving():
            return
        
        if hasattr(self, 'mock_mode') and self.mock_mode:
            self.logger.info("Mock Shared Memory Receiver started")
        else:
            self.logger.info("Shared Memory Receiver started")
        
        self.logger.info("Press 'q' to quit")
        
        frame_count = 0
        start_time = time.time()
        
        try:
            while self.is_receiving:
                result = self.receive_frame()
                
                if result is not None:
                    image, timestamp = result
                    frame_count += 1
                    
                    # FPS計算
                    elapsed_time = time.time() - start_time
                    fps = frame_count / elapsed_time if elapsed_time > 0 else 0
                    
                    # 画像を表示
                    cv2.imshow('Shared Memory Receiver', image)
                    
                    # 情報を表示
                    mode_text = "MOCK" if hasattr(self, 'mock_mode') and self.mock_mode else "REAL"
                    info_text = f"FPS: {fps:.1f} | Frames: {frame_count} | Size: {image.shape[1]}x{image.shape[0]} | Mode: {mode_text}"
                    self.logger.info(info_text)
                    
                    # キー入力チェック
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('q'):
                        break
                else:
                    # フレームがない場合は少し待機
                    time.sleep(0.01)
        
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        
        finally:
            cv2.destroyAllWindows()
            self.stop_receiving()
            self.logger.info("Receiver stopped")

def main():
    """メイン関数"""
    print("😊 Shared Memory Receiver - SmileSlide")
    print("=" * 50)
    
    receiver = SharedMemoryReceiver("SmileSlide")
    receiver.run_receiver()

if __name__ == "__main__":
    main() 