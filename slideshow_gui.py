import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import time
import os
from PIL import Image, ImageTk, ImageDraw
import cv2
import numpy as np
from typing import List, Tuple, Optional
from smile_detector import SmileDetector
import queue
from datetime import datetime
# from streaming_manager import StreamingManager # ストリーミング機能を削除
import math
import warnings

# libpng警告を抑制
warnings.filterwarnings('ignore', category=UserWarning, module='PIL')

class SmileSlideshowGUI:
    """Smile Detection Slideshow GUI Class"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("😊 SmileSlide - AI-Powered Smile Detection")
        self.root.geometry("1600x1000")
        self.root.configure(bg='#1a1a2e')
        
        # カラーテーマ
        self.colors = {
            'bg_dark': '#000000',
            'bg_medium': '#1a1a1a',
            'bg_light': '#2a2a2a',
            'accent': '#ffffff',
            'accent_light': '#cccccc',
            'text_primary': '#ffffff',
            'text_secondary': '#cccccc',
            'success': '#ffffff',
            'warning': '#cccccc',
            'error': '#ffffff',
            'gradient_start': '#ffffff',
            'gradient_end': '#cccccc'
        }
        
        # 笑顔検出器
        self.smile_detector = SmileDetector()
        
        # スライドショー関連
        self.image_list = []
        self.current_index = 0
        self.is_playing = False
        self.slide_interval = 3.0  # 秒
        
        # 画像表示用
        self.current_image = None
        self.photo = None
        self.processed_image = None  # バウンディングボックス付き画像
        
        # リアルタイム分析用
        self.analysis_queue = queue.Queue()
        self.is_analyzing = False
        self.analysis_thread = None
        self.update_timer = None
        
        # 設定
        self.min_smile_threshold = 50.0  # 最小笑顔度閾値（%）（30→50）
        self.show_bounding_boxes = True  # バウンディングボックス表示
        self.auto_start_slideshow = True  # 自動スライドショー開始
        self.crop_smile = False  # 笑顔部分をクロップするかどうか
        
        # 全画面表示用
        self.fullscreen_window = None
        self.fullscreen_photo = None
        
        # マルチプロトコルストリーミング用
        # self.streaming_manager = StreamingManager()  # ストリーミング機能を削除
        # self.streaming_enabled = False
        # self.stream_name = "SmileSlide"
        
        # アニメーション用
        self.animation_frames = 0
        self.pulse_animation = 0
        
        self.setup_ui()
        self.setup_styles()
        self.start_animations()
        
    def setup_styles(self):
        """GUIスタイルを設定"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # カスタムスタイル
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 24, 'bold'), 
                       foreground=self.colors['text_primary'],
                       background=self.colors['bg_dark'])
        
        style.configure('Subtitle.TLabel', 
                       font=('Segoe UI', 14), 
                       foreground=self.colors['text_secondary'],
                       background=self.colors['bg_dark'])
        
        style.configure('Info.TLabel', 
                       font=('Segoe UI', 11), 
                       foreground=self.colors['text_secondary'],
                       background=self.colors['bg_dark'])
        
        style.configure('Control.TButton',
                       font=('Segoe UI', 11, 'bold'),
                       padding=(15, 8),
                       background=self.colors['accent'],
                       foreground='#000000')  # 文字色を黒に変更
        
        # ボタンの状態別スタイルも設定
        style.map('Control.TButton',
                 background=[('active', self.colors['accent_light'])],
                 foreground=[('active', '#000000'), ('!active', '#000000')])
        
        style.configure('Success.TButton',
                       font=('Segoe UI', 11, 'bold'),
                       padding=(15, 8),
                       background=self.colors['success'],
                       foreground='#000000')  # 文字色を黒に変更
        
        style.map('Success.TButton',
                 background=[('active', self.colors['accent_light'])],
                 foreground=[('active', '#000000'), ('!active', '#000000')])
        
        style.configure('Warning.TButton',
                       font=('Segoe UI', 11, 'bold'),
                       padding=(15, 8),
                       background=self.colors['warning'],
                       foreground='#000000')  # 文字色を黒に変更
        
        style.map('Warning.TButton',
                 background=[('active', self.colors['accent_light'])],
                 foreground=[('active', '#000000'), ('!active', '#000000')])
        
        style.configure('Progress.Horizontal.TProgressbar',
                       troughcolor=self.colors['bg_light'],
                       background='#00ff00',  # 緑色のプログレスバー
                       bordercolor='#00ff00',
                       lightcolor='#00ff00',
                       darkcolor='#00cc00')
        
        # カスタムフレームスタイル
        style.configure('Card.TFrame',
                       background=self.colors['bg_medium'],
                       relief='flat',
                       borderwidth=0)
        
        style.configure('Glass.TFrame',
                       background=self.colors['bg_light'],
                       relief='flat',
                       borderwidth=0)
    
    def setup_ui(self):
        """UIコンポーネントを設定"""
        # メインフレーム
        main_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # ヘッダー
        header_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        # ステータス表示
        status_frame = tk.Frame(header_frame, bg=self.colors['bg_dark'])
        status_frame.pack(side=tk.RIGHT)
        
        self.status_label = ttk.Label(status_frame, 
                                     text="Ready to analyze", 
                                     style='Info.TLabel')
        self.status_label.pack(side=tk.RIGHT)
        
        # コントロールカード
        control_card = ttk.Frame(main_frame, style='Card.TFrame')
        control_card.pack(fill=tk.X, pady=(0, 20))
        
        # ディレクトリ選択セクション
        dir_section = ttk.Frame(control_card, style='Card.TFrame')
        dir_section.pack(fill=tk.X, padx=20, pady=15)
        
        dir_title = ttk.Label(dir_section, text="📁 Image Directory", style='Subtitle.TLabel')
        dir_title.pack(anchor=tk.W, pady=(0, 10))
        
        dir_frame = tk.Frame(dir_section, bg=self.colors['bg_medium'])
        dir_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.dir_var = tk.StringVar()
        self.dir_entry = ttk.Entry(dir_frame, textvariable=self.dir_var, 
                                  font=('Segoe UI', 11), width=60)
        self.dir_entry.pack(side=tk.LEFT, padx=15, pady=15, fill=tk.X, expand=True)
        
        browse_btn = ttk.Button(dir_frame, text="Browse", 
                               command=self.select_directory,
                               style='Control.TButton')
        browse_btn.pack(side=tk.RIGHT, padx=(10, 15), pady=15)
        
        # 設定セクション
        settings_section = ttk.Frame(control_card, style='Card.TFrame')
        settings_section.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        settings_title = ttk.Label(settings_section, text="⚙️ Settings", style='Subtitle.TLabel')
        settings_title.pack(anchor=tk.W, pady=(0, 15))
        
        # 設定グリッド
        settings_grid = tk.Frame(settings_section, bg=self.colors['bg_medium'])
        settings_grid.pack(fill=tk.X, padx=15, pady=15)
        
        # 第1行
        row1 = tk.Frame(settings_grid, bg=self.colors['bg_medium'])
        row1.pack(fill=tk.X, pady=(0, 10))
        
        # 笑顔度閾値設定
        threshold_frame = tk.Frame(row1, bg=self.colors['bg_medium'])
        threshold_frame.pack(side=tk.LEFT, padx=(0, 30))
        
        ttk.Label(threshold_frame, text="Min Smile Score (%):", style='Info.TLabel').pack(side=tk.LEFT)
        self.threshold_var = tk.DoubleVar(value=50.0)  # デフォルト値を50に変更
        threshold_spin = ttk.Spinbox(threshold_frame, 
                                    from_=0.0, to=100.0, 
                                    increment=0.5,
                                    textvariable=self.threshold_var,
                                    width=10,
                                    font=('Segoe UI', 11))
        threshold_spin.pack(side=tk.LEFT, padx=(10, 0))
        
        # バウンディングボックス表示設定
        bbox_frame = tk.Frame(row1, bg=self.colors['bg_medium'])
        bbox_frame.pack(side=tk.LEFT, padx=(0, 30))
        
        self.bbox_var = tk.BooleanVar(value=True)
        bbox_check = ttk.Checkbutton(bbox_frame, 
                                    text="Show Bounding Boxes", 
                                    variable=self.bbox_var,
                                    command=self.toggle_bounding_boxes,
                                    style='Info.TLabel')
        bbox_check.pack(side=tk.LEFT)
        
        # 状態表示ラベルを追加
        self.bbox_status_label = ttk.Label(bbox_frame, text="[ON]", style='Info.TLabel', foreground=self.colors['success'])
        self.bbox_status_label.pack(side=tk.LEFT, padx=(5, 0))
        
        # 笑顔クロップ設定
        crop_frame = tk.Frame(row1, bg=self.colors['bg_medium'])
        crop_frame.pack(side=tk.LEFT, padx=(0, 30))
        
        self.crop_smile_var = tk.BooleanVar(value=False)
        crop_smile_check = ttk.Checkbutton(crop_frame, 
                                          text="Crop Smile Parts", 
                                          variable=self.crop_smile_var,
                                          command=self.toggle_crop_smile,
                                          style='Info.TLabel')
        crop_smile_check.pack(side=tk.LEFT)
        
        # 状態表示ラベルを追加
        self.crop_status_label = ttk.Label(crop_frame, text="[OFF]", style='Info.TLabel', foreground=self.colors['text_secondary'])
        self.crop_status_label.pack(side=tk.LEFT, padx=(5, 0))
        
        # 自動スライドショー設定
        auto_frame = tk.Frame(row1, bg=self.colors['bg_medium'])
        auto_frame.pack(side=tk.LEFT)
        
        self.auto_slideshow_var = tk.BooleanVar(value=True)
        auto_slideshow_check = ttk.Checkbutton(auto_frame, 
                                              text="Auto Start Slideshow", 
                                              variable=self.auto_slideshow_var,
                                              command=self.toggle_auto_slideshow,
                                              style='Info.TLabel')
        auto_slideshow_check.pack(side=tk.LEFT)
        
        # 状態表示ラベルを追加
        self.auto_status_label = ttk.Label(auto_frame, text="[ON]", style='Info.TLabel', foreground=self.colors['success'])
        self.auto_status_label.pack(side=tk.LEFT, padx=(5, 0))
        
        # 分析ボタン
        analyze_frame = tk.Frame(control_card, bg=self.colors['bg_medium'])
        analyze_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        # 分析ボタンと中断ボタンを横に並べる
        button_frame = tk.Frame(analyze_frame, bg=self.colors['bg_medium'])
        button_frame.pack(pady=15)
        
        self.analyze_button = ttk.Button(button_frame, text="🚀 Start Real-time Analysis", 
                                        command=self.start_realtime_analysis,
                                        style='Success.TButton')
        self.analyze_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_analyze_button = ttk.Button(button_frame, text="⏹ Stop Analysis", 
                                             command=self.stop_realtime_analysis,
                                             style='Warning.TButton',
                                             state='disabled')  # 初期状態は無効
        self.stop_analyze_button.pack(side=tk.LEFT)
        
        # 進捗バー
        progress_frame = tk.Frame(control_card, bg=self.colors['bg_medium'])
        progress_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, 
                                           variable=self.progress_var,
                                           style='Progress.Horizontal.TProgressbar',
                                           length=400)
        self.progress_bar.pack(fill=tk.X, pady=10)
        
        # カウント表示
        self.count_label = ttk.Label(progress_frame, 
                                    text="", 
                                    style='Info.TLabel')
        self.count_label.pack(pady=(5, 0))
        
        # メインコンテンツフレーム
        content_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # 左側：画像表示エリア
        left_frame = tk.Frame(content_frame, bg=self.colors['bg_dark'])
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # スライドショーカード
        slideshow_card = ttk.Frame(left_frame, style='Card.TFrame')
        slideshow_card.pack(fill=tk.BOTH, expand=True)
        
        # スライドショーコントロール
        slideshow_control_frame = tk.Frame(slideshow_card, bg=self.colors['bg_medium'])
        slideshow_control_frame.pack(fill=tk.X, padx=20, pady=15)
        
        # スライドショー設定
        slideshow_settings_frame = tk.Frame(slideshow_control_frame, bg=self.colors['bg_medium'])
        slideshow_settings_frame.pack(side=tk.LEFT)
        
        ttk.Label(slideshow_settings_frame, text="Display Interval (sec):", style='Info.TLabel').pack(side=tk.LEFT)
        self.interval_var = tk.DoubleVar(value=3.0)
        interval_spin = ttk.Spinbox(slideshow_settings_frame, 
                                   from_=1.0, to=10.0, 
                                   increment=0.5,
                                   textvariable=self.interval_var,
                                   width=10,
                                   font=('Segoe UI', 11))
        interval_spin.pack(side=tk.LEFT, padx=(10, 0))
        
        # スライドショーボタン
        button_frame = tk.Frame(slideshow_control_frame, bg=self.colors['bg_medium'])
        button_frame.pack(side=tk.RIGHT)
        
        self.play_button = ttk.Button(button_frame, text="▶ Start", 
                                     command=self.toggle_slideshow,
                                     style='Control.TButton')
        self.play_button.pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(button_frame, text="⏹ Stop", 
                  command=self.stop_slideshow,
                  style='Control.TButton').pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(button_frame, text="⏮ Prev", 
                  command=self.previous_image,
                  style='Control.TButton').pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(button_frame, text="⏭ Next", 
                  command=self.next_image,
                  style='Control.TButton').pack(side=tk.LEFT, padx=(0, 5))
        
        # 全画面表示ボタン
        ttk.Button(button_frame, text="🖥 Fullscreen", 
                  command=self.toggle_fullscreen,
                  style='Control.TButton').pack(side=tk.LEFT, padx=(5, 0))
        
        # 画像表示エリア
        display_frame = tk.Frame(slideshow_card, bg=self.colors['bg_light'], relief=tk.FLAT, bd=0)
        display_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 15))
        
        # 画像キャンバス
        self.canvas = tk.Canvas(display_frame, bg=self.colors['bg_light'], highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 画像情報表示
        info_display_frame = tk.Frame(slideshow_card, bg=self.colors['bg_medium'])
        info_display_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        self.image_info_label = ttk.Label(info_display_frame, 
                                         text="", 
                                         style='Info.TLabel')
        self.image_info_label.pack()
        
        # Streaming情報表示
        # self.spout_info_label = ttk.Label(info_display_frame, 
        #                                text=self.streaming_manager.get_status(), 
        #                                style='Info.TLabel') # ストリーミング機能を削除
        # self.spout_info_label.pack()
        
        # 右側：ログ表示エリア
        right_frame = tk.Frame(content_frame, bg=self.colors['bg_dark'])
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
        
        # ログカード
        log_card = ttk.Frame(right_frame, style='Card.TFrame')
        log_card.pack(fill=tk.BOTH, expand=True)
        
        # ログタイトル
        log_title = ttk.Label(log_card, text="📋 Analysis Log", style='Subtitle.TLabel')
        log_title.pack(pady=(20, 10))
        
        # ログ表示エリア
        log_frame = tk.Frame(log_card, bg=self.colors['bg_light'], relief=tk.FLAT, bd=0)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 15))
        
        # ログテキストエリア
        self.log_text = scrolledtext.ScrolledText(
            log_frame, 
            bg=self.colors['bg_light'], 
            fg=self.colors['text_primary'],
            font=('Consolas', 10),
            wrap=tk.WORD,
            height=20,
            insertbackground=self.colors['text_primary'],
            selectbackground=self.colors['accent']
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ログクリアボタン
        clear_frame = tk.Frame(log_card, bg=self.colors['bg_medium'])
        clear_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        ttk.Button(clear_frame, text="Clear Log", 
                  command=self.clear_log,
                  style='Control.TButton').pack(pady=10)
        
        # スライドショースレッド
        self.slideshow_thread = None
        
    def toggle_streaming(self):
        """マルチプロトコルストリーミング機能を切り替え"""
        # self.streaming_enabled = self.spout_var.get() # ストリーミング機能を削除
        # if self.streaming_enabled:
        #     self.start_streaming()
        # else:
        #     self.stop_streaming()
        pass # ストリーミング機能を削除
    
    def toggle_protocol(self, protocol_name: str):
        """プロトコルを切り替え"""
        # if protocol_name in self.protocol_buttons: # ストリーミング機能を削除
        #     button = self.protocol_buttons[protocol_name]
        #     current_state = self.streaming_manager.protocols[protocol_name]['enabled'] # ストリーミング機能を削除
            
        #     if current_state:
        #         self.streaming_manager.disable_protocol(protocol_name) # ストリーミング機能を削除
        #         button.config(style='Control.TButton')
        #         self.log_message(f"Disabled {protocol_name.upper()} protocol")
        #     else:
        #         self.streaming_manager.enable_protocol(protocol_name) # ストリーミング機能を削除
        #         button.config(style='Control.TButton')
        #         self.log_message(f"Enabled {protocol_name.upper()} protocol")
            
        #     # 状態表示を更新
        #     self.spout_info_label.config(text=self.streaming_manager.get_status()) # ストリーミング機能を削除
        pass # ストリーミング機能を削除
    
    def toggle_auto_slideshow(self):
        """自動スライドショー機能を切り替え"""
        self.auto_start_slideshow = self.auto_slideshow_var.get()
        # 状態表示を更新
        if self.auto_start_slideshow:
            self.auto_status_label.config(text="[ON]", foreground=self.colors['success'])
        else:
            self.auto_status_label.config(text="[OFF]", foreground=self.colors['text_secondary'])
    
    def stop_realtime_analysis(self):
        """リアルタイム分析を停止"""
        self.is_analyzing = False
        self.analyze_button.config(text="🚀 Start Real-time Analysis", state='normal')
        self.stop_analyze_button.config(state='disabled')
        self.status_label.config(text="Analysis stopped")
        self.log_message("Real-time analysis stopped")
        
        if self.update_timer:
            self.root.after_cancel(self.update_timer)
            self.update_timer = None
    
    def start_streaming(self):
        """マルチプロトコルストリーミングを開始"""
        try:
            # ストリーミング機能は削除済み
            pass
        except Exception as e:
            self.log_message(f"Streaming error: {e}")
    
    def stop_streaming(self):
        """マルチプロトコルストリーミングを停止"""
        try:
            # self.streaming_manager.stop_stream() # ストリーミング機能を削除
            # self.spout_info_label.config(text="Streaming: Disabled") # ストリーミング機能を削除
            self.log_message("Multi-protocol streaming stopped")
        except Exception as e:
            self.log_message(f"Streaming stop error: {e}")
    
    def send_frame_to_streaming(self, image):
        """画像をマルチプロトコルストリーミングに送信"""
        try:
            # if self.streaming_enabled and self.streaming_manager.is_streaming: # ストリーミング機能を削除
            #     success = self.streaming_manager.send_frame(image) # ストリーミング機能を削除
            #     if success: # ストリーミング機能を削除
            #         enabled_protocols = self.streaming_manager.get_enabled_protocols() # ストリーミング機能を削除
            #         self.log_message(f"Frame sent via {', '.join(enabled_protocols)}") # ストリーミング機能を削除
            #     else: # ストリーミング機能を削除
            #         self.log_message("Failed to send frame via streaming") # ストリーミング機能を削除
            pass # ストリーミング機能を削除
        except Exception as e:
            self.log_message(f"Streaming send error: {e}")
    
    def toggle_fullscreen(self):
        """全画面表示を切り替え"""
        if self.fullscreen_window is None:
            self.start_fullscreen()
        else:
            self.stop_fullscreen()
    
    def start_fullscreen(self):
        """全画面表示を開始"""
        # 画像リストが空でもフルスクリーンモードに入れるように修正
        # if not self.image_list: # ストリーミング機能を削除
        #     messagebox.showwarning("Warning", "No images to display") # ストリーミング機能を削除
        #     return # ストリーミング機能を削除
        
        # 全画面ウィンドウを作成
        self.fullscreen_window = tk.Toplevel(self.root)
        self.fullscreen_window.title("SmileSlide - Fullscreen")
        self.fullscreen_window.configure(bg='black')
        
        # 全画面表示
        self.fullscreen_window.attributes('-fullscreen', True)
        self.fullscreen_window.attributes('-topmost', True)
        
        # 全画面キャンバス
        self.fullscreen_canvas = tk.Canvas(self.fullscreen_window, bg='black', highlightthickness=0)
        self.fullscreen_canvas.pack(fill=tk.BOTH, expand=True)
        
        # キーバインド
        self.fullscreen_window.bind('<Escape>', lambda e: self.stop_fullscreen())
        self.fullscreen_window.bind('<Left>', lambda e: self.fullscreen_previous_image())
        self.fullscreen_window.bind('<Right>', lambda e: self.fullscreen_next_image())
        self.fullscreen_window.bind('<space>', lambda e: self.toggle_fullscreen_slideshow())
        
        # 画像がある場合は表示、ない場合はメッセージを表示
        if self.image_list:
            self.display_fullscreen_image()
            # 全画面スライドショーを開始
            self.start_fullscreen_slideshow()
        else:
            self.display_fullscreen_no_images()
    
    def display_fullscreen_no_images(self):
        """画像がない場合の全画面表示"""
        try:
            screen_width = self.fullscreen_window.winfo_screenwidth()
            screen_height = self.fullscreen_window.winfo_screenheight()
            
            # キャンバスをクリア
            self.fullscreen_canvas.delete("all")
            
            # メッセージを表示
            message_text = "No images detected yet.\n\nPlease start real-time analysis\nor wait for smile detection."
            self.fullscreen_canvas.create_text(
                screen_width // 2, screen_height // 2 - 50,
                text=message_text,
                fill='white',
                font=('Arial', 24, 'bold'),
                anchor=tk.CENTER,
                justify=tk.CENTER
            )
            
            # 操作方法を表示
            help_text = "Press ESC to exit fullscreen mode"
            self.fullscreen_canvas.create_text(
                screen_width // 2, screen_height - 100,
                text=help_text,
                fill='#888888',
                font=('Arial', 16),
                anchor=tk.CENTER
            )
            
            # リアルタイムで画像が追加された場合の処理を開始
            self.start_fullscreen_monitoring()
            
        except Exception as e:
            print(f"Fullscreen no images display error: {e}")
    
    def start_fullscreen_monitoring(self):
        """全画面モードでの画像監視を開始"""
        def monitor_images():
            while self.fullscreen_window and self.fullscreen_window.winfo_exists():
                if self.image_list and self.current_index < len(self.image_list):
                    # 画像が追加された場合、表示を更新
                    self.fullscreen_window.after(0, self.display_fullscreen_image)
                    # スライドショーを開始（まだ開始されていない場合）
                    if not hasattr(self, 'fullscreen_slideshow_thread') or not self.fullscreen_slideshow_thread.is_alive():
                        self.fullscreen_window.after(0, self.start_fullscreen_slideshow)
                    break
                time.sleep(0.5)  # 0.5秒ごとにチェック
        
        # 監視スレッドを開始
        self.fullscreen_monitor_thread = threading.Thread(target=monitor_images, daemon=True)
        self.fullscreen_monitor_thread.start()
    
    def stop_fullscreen(self):
        """全画面表示を停止"""
        if self.fullscreen_window:
            self.fullscreen_window.destroy()
            self.fullscreen_window = None
            self.fullscreen_canvas = None
            self.fullscreen_photo = None
    
    def display_fullscreen_image(self):
        """全画面で現在の画像を表示"""
        if not self.image_list or self.current_index >= len(self.image_list):
            # 画像がない場合はメッセージを表示
            self.display_fullscreen_no_images()
            return
        
        # 画像リストの要素数を確認して適切に処理
        if len(self.image_list[self.current_index]) == 5:
            image_path, smile_score, face_count, processed_img, cropped_smile_img = self.image_list[self.current_index]
        else:
            # 古い形式のデータの場合
            image_path, smile_score, face_count, processed_img = self.image_list[self.current_index]
            cropped_smile_img = None
        
        try:
            # 表示する画像を決定
            display_image = None
            
            # 笑顔クロップが有効で、クロップされた画像がある場合
            if self.crop_smile and cropped_smile_img is not None:
                display_image = cropped_smile_img
            # バウンディングボックス表示が有効で、処理済み画像がある場合
            elif (self.show_bounding_boxes and 
                  processed_img is not None and 
                  smile_score >= self.min_smile_threshold):
                display_image = processed_img
            else:
                # 元の画像を使用
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    display_image = cv2.imread(image_path)
            
            if display_image is None:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    display_image = cv2.imread(image_path)
            
            # OpenCV画像をPIL画像に変換
            display_image_rgb = cv2.cvtColor(display_image, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(display_image_rgb)
            
            # 全画面サイズに合わせてリサイズ
            screen_width = self.fullscreen_window.winfo_screenwidth()
            screen_height = self.fullscreen_window.winfo_screenheight()
            
            # アスペクト比を保持してリサイズ
            img_width, img_height = image.size
            ratio = min(screen_width / img_width, screen_height / img_height)
            new_width = int(img_width * ratio)
            new_height = int(img_height * ratio)
            
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # PhotoImageに変換
            self.fullscreen_photo = ImageTk.PhotoImage(image)
            
            # キャンバスに表示
            self.fullscreen_canvas.delete("all")
            x = (screen_width - self.fullscreen_photo.width()) // 2
            y = (screen_height - self.fullscreen_photo.height()) // 2
            self.fullscreen_canvas.create_image(x, y, anchor=tk.NW, image=self.fullscreen_photo)
            
            # 情報をオーバーレイ表示
            filename = os.path.basename(image_path)
            display_mode = "Cropped Smile" if (self.crop_smile and cropped_smile_img is not None) else "Bounding Box" if (self.show_bounding_boxes and smile_score >= self.min_smile_threshold) else "Original"
            info_text = f"{filename} | Smile: {smile_score:.1f}% | Faces: {face_count} | Display: {display_mode} | {self.current_index + 1}/{len(self.image_list)}"
            self.fullscreen_canvas.create_text(
                screen_width // 2, screen_height - 50,
                text=info_text,
                fill='white',
                font=('Arial', 16, 'bold'),
                anchor=tk.CENTER
            )
            
        except Exception as e:
            print(f"Fullscreen image display error: {e}")
            # エラーが発生した場合はメッセージを表示
            self.display_fullscreen_no_images()
    
    def start_fullscreen_slideshow(self):
        """全画面スライドショーを開始"""
        if not hasattr(self, 'fullscreen_slideshow_thread') or not self.fullscreen_slideshow_thread.is_alive():
            self.fullscreen_slideshow_thread = threading.Thread(target=self._fullscreen_slideshow_loop, daemon=True)
            self.fullscreen_slideshow_thread.start()
    
    def _fullscreen_slideshow_loop(self):
        """全画面スライドショーループ"""
        while self.fullscreen_window and self.fullscreen_window.winfo_exists():
            time.sleep(self.slide_interval)
            if self.fullscreen_window and self.fullscreen_window.winfo_exists() and self.image_list:
                self.fullscreen_window.after(0, self.fullscreen_next_image)
    
    def fullscreen_next_image(self):
        """全画面で次の画像に移動"""
        if self.image_list:
            self.current_index = (self.current_index + 1) % len(self.image_list)
            self.display_fullscreen_image()
        else:
            # 画像がない場合はメッセージを表示
            self.display_fullscreen_no_images()
    
    def fullscreen_previous_image(self):
        """全画面で前の画像に移動"""
        if self.image_list:
            self.current_index = (self.current_index - 1) % len(self.image_list)
            self.display_fullscreen_image()
        else:
            # 画像がない場合はメッセージを表示
            self.display_fullscreen_no_images()
    
    def toggle_fullscreen_slideshow(self):
        """全画面スライドショーの一時停止/再開"""
        # 実装は簡略化（必要に応じて追加）
        pass
        
    def log_message(self, message):
        """ログメッセージを追加"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
        # ログが長すぎる場合は古い部分を削除
        if int(self.log_text.index('end-1c').split('.')[0]) > 1000:
            self.log_text.delete('1.0', '500.0')
    
    def clear_log(self):
        """ログをクリア"""
        self.log_text.delete('1.0', tk.END)
    
    def toggle_bounding_boxes(self):
        """バウンディングボックス表示を切り替え"""
        self.show_bounding_boxes = self.bbox_var.get()
        # 状態表示を更新
        if self.show_bounding_boxes:
            self.bbox_status_label.config(text="[ON]", foreground=self.colors['success'])
        else:
            self.bbox_status_label.config(text="[OFF]", foreground=self.colors['text_secondary'])
        if self.image_list:
            self.display_current_image()
    
    def toggle_crop_smile(self):
        """笑顔クロップ機能を切り替え"""
        self.crop_smile = self.crop_smile_var.get()
        # 状態表示を更新
        if self.crop_smile:
            self.crop_status_label.config(text="[ON]", foreground=self.colors['success'])
        else:
            self.crop_status_label.config(text="[OFF]", foreground=self.colors['text_secondary'])
        if self.image_list:
            self.display_current_image()
    
    def select_directory(self):
        """ディレクトリを選択"""
        directory = filedialog.askdirectory(title="Select Image Directory")
        if directory:
            self.dir_var.set(directory)
            self.status_label.config(text=f"Directory selected: {directory}")
            self.log_message(f"Directory selected: {directory}")
    
    def start_realtime_analysis(self):
        """リアルタイム分析を開始"""
        directory = self.dir_var.get()
        if not directory or not os.path.exists(directory):
            messagebox.showerror("Error", "Please select a valid directory")
            return
        
        # 分析が既に実行中の場合は何もしない
        if self.is_analyzing:
            return
        
        self.is_analyzing = True
        self.analyze_button.config(text="Analysis in Progress...", state='disabled')
        self.stop_analyze_button.config(state='normal')  # 中断ボタンを有効化
        self.status_label.config(text="Real-time analysis in progress...")
        
        # 設定を更新
        self.min_smile_threshold = self.threshold_var.get()
        
        # ログをクリア
        self.clear_log()
        self.log_message("Real-time analysis started")
        self.log_message(f"Minimum smile threshold: {self.min_smile_threshold}%")
        self.log_message(f"Bounding box display: {'ON' if self.show_bounding_boxes else 'OFF'}")
        self.log_message(f"Smile cropping: {'ON' if self.crop_smile else 'OFF'}")
        # self.log_message(f"Spout status: {self.streaming_manager.get_status()}") # ストリーミング機能を削除
        self.log_message(f"Auto slideshow: {'ON' if self.auto_start_slideshow else 'OFF'}")
        
        # 画像リストをクリア
        self.image_list = []
        self.current_index = 0
        
        # 分析スレッドを開始
        self.analysis_thread = threading.Thread(target=self._realtime_analysis_thread, 
                                              args=(directory,), 
                                              daemon=True)
        self.analysis_thread.start()
        
        # UI更新タイマーを開始
        self.update_timer = self.root.after(100, self._update_ui_from_queue)
    
    def _realtime_analysis_thread(self, directory):
        """リアルタイム分析スレッド"""
        try:
            # 画像ファイルを取得
            supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
            image_files = []
            
            for filename in os.listdir(directory):
                if any(filename.lower().endswith(fmt) for fmt in supported_formats):
                    image_files.append(os.path.join(directory, filename))
            
            if not image_files:
                self.analysis_queue.put(("error", "No image files found"))
                return
            
            self.analysis_queue.put(("log", f"Analysis target: {len(image_files)} images"))
            
            # 各画像を分析
            for i, image_path in enumerate(image_files):
                if not self.is_analyzing:
                    break
                
                filename = os.path.basename(image_path)
                self.analysis_queue.put(("log", f"Analyzing: {filename}"))
                
                # 笑顔検出を実行
                smile_score, face_count, processed_img, cropped_smile_img = self.smile_detector.detect_smile(
                    image_path, 
                    min_smile_threshold=self.min_smile_threshold,
                    crop_smile=self.crop_smile
                )
                
                # 笑顔度が閾値以上の画像のみを追加
                if smile_score >= self.min_smile_threshold:
                    self.analysis_queue.put(("result", (image_path, smile_score, face_count, processed_img, cropped_smile_img)))
                    self.analysis_queue.put(("log", f"✓ {filename}: Smile {smile_score:.1f}%, Faces {face_count}"))
                    
                    # リアルタイムSpout送信（笑顔検出された瞬間に送信）
                    # if self.streaming_enabled and self.streaming_manager.is_streaming: # ストリーミング機能を削除
                    #     self.analysis_queue.put(("spout_send", (image_path, processed_img, smile_score, face_count))) # ストリーミング機能を削除
                    #     self.log_message(f"�� Streaming: Sending {filename} (Smile: {smile_score:.1f}%)") # ストリーミング機能を削除
                else:
                    self.analysis_queue.put(("log", f"✗ {filename}: Smile {smile_score:.1f}% (below threshold)"))
                
                # 進捗を更新
                progress = (i + 1) / len(image_files) * 100
                self.analysis_queue.put(("progress", progress))
                
                # 少し待機（UIの応答性を保つため）
                time.sleep(0.1)
            
            # 分析完了
            self.analysis_queue.put(("complete", len(image_files)))
            
        except Exception as e:
            self.analysis_queue.put(("error", f"Error during analysis: {e}"))
    
    def _update_ui_from_queue(self):
        """キューから結果を取得してUIを更新"""
        try:
            while not self.analysis_queue.empty():
                msg_type, data = self.analysis_queue.get_nowait()
                
                if msg_type == "result":
                    image_path, smile_score, face_count, processed_img, cropped_smile_img = data
                    self.image_list.append((image_path, smile_score, face_count, processed_img, cropped_smile_img))
                    
                    # 笑顔度でソート（降順）
                    self.image_list.sort(key=lambda x: x[1], reverse=True)
                    
                    # 現在の画像を更新
                    if len(self.image_list) == 1:
                        self.current_index = 0
                        self.display_current_image()
                        
                        # フルスクリーンモードが有効な場合、表示を更新
                        if self.fullscreen_window and self.fullscreen_window.winfo_exists():
                            self.display_fullscreen_image()
                            # 全画面スライドショーを開始（まだ開始されていない場合）
                            if not hasattr(self, 'fullscreen_slideshow_thread') or not self.fullscreen_slideshow_thread.is_alive():
                                self.start_fullscreen_slideshow()
                        
                        # 自動スライドショー開始
                        if self.auto_start_slideshow:
                            self.root.after(1000, self.start_slideshow)  # 1秒後に開始
                    
                    # カウントを更新
                    self.count_label.config(text=f"Detected: {len(self.image_list)} images")
                
                elif msg_type == "progress":
                    self.progress_var.set(data)
                
                elif msg_type == "complete":
                    total_count = data
                    self.status_label.config(text=f"Real-time analysis completed: {total_count} images analyzed")
                    self.log_message(f"Analysis completed: {len(self.image_list)} out of {total_count} images detected smiles")
                    
                    # ボタンを再度有効化
                    self.analyze_button.config(text="🚀 Start Real-time Analysis", state='normal')
                    self.stop_analyze_button.config(state='disabled')
                    self.is_analyzing = False
                    
                    # 自動スライドショー開始（まだ開始されていない場合）
                    if self.auto_start_slideshow and not self.is_playing and self.image_list:
                        self.root.after(1000, self.start_slideshow)
                    
                    # UI更新タイマーを停止
                    if self.update_timer:
                        self.root.after_cancel(self.update_timer)
                        self.update_timer = None
                
                elif msg_type == "error":
                    messagebox.showerror("Error", data)
                    self.log_message(f"Error: {data}")
                    
                    # ボタンを再度有効化
                    self.analyze_button.config(text="🚀 Start Real-time Analysis", state='normal')
                    self.stop_analyze_button.config(state='disabled')
                    self.is_analyzing = False
                    
                    # UI更新タイマーを停止
                    if self.update_timer:
                        self.root.after_cancel(self.update_timer)
                        self.update_timer = None
                
                elif msg_type == "log":
                    self.log_message(data)
                
                # elif msg_type == "spout_send": # ストリーミング機能を削除
                #     image_path, processed_img, smile_score, face_count = data # ストリーミング機能を削除
                #     self.send_frame_to_streaming(processed_img if processed_img is not None else cv2.imread(image_path)) # ストリーミング機能を削除
                #     self.log_message(f"🎥 Streaming: Sent {os.path.basename(image_path)} (Smile: {smile_score:.1f}%)") # ストリーミング機能を削除
            
            # 次の更新をスケジュール
            if self.is_analyzing:
                self.update_timer = self.root.after(100, self._update_ui_from_queue)
                
        except Exception as e:
            print(f"UI update error: {e}")
    
    def display_current_image(self):
        """現在の画像を表示"""
        if not self.image_list or self.current_index >= len(self.image_list):
            return
        
        # 画像リストの要素数を確認して適切に処理
        if len(self.image_list[self.current_index]) == 5:
            image_path, smile_score, face_count, processed_img, cropped_smile_img = self.image_list[self.current_index]
        else:
            # 古い形式のデータの場合
            image_path, smile_score, face_count, processed_img = self.image_list[self.current_index]
            cropped_smile_img = None
        
        try:
            # 表示する画像を決定
            display_image = None
            
            # 笑顔クロップが有効で、クロップされた画像がある場合
            if self.crop_smile and cropped_smile_img is not None:
                display_image = cropped_smile_img
            # バウンディングボックス表示が有効で、処理済み画像がある場合
            elif (self.show_bounding_boxes and 
                  processed_img is not None and 
                  smile_score >= self.min_smile_threshold):
                display_image = processed_img
            else:
                # 元の画像を使用
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    display_image = cv2.imread(image_path)
            
            if display_image is None:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    display_image = cv2.imread(image_path)
            
            # OpenCV画像をPIL画像に変換
            display_image_rgb = cv2.cvtColor(display_image, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(display_image_rgb)
            
            # キャンバスサイズに合わせてリサイズ
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            if canvas_width > 1 and canvas_height > 1:
                # アスペクト比を保持してリサイズ
                img_width, img_height = image.size
                ratio = min(canvas_width / img_width, canvas_height / img_height)
                new_width = int(img_width * ratio)
                new_height = int(img_height * ratio)
                
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # PhotoImageに変換
            self.photo = ImageTk.PhotoImage(image)
            
            # キャンバスに表示
            self.canvas.delete("all")
            x = (self.canvas.winfo_width() - self.photo.width()) // 2
            y = (self.canvas.winfo_height() - self.photo.height()) // 2
            self.canvas.create_image(x, y, anchor=tk.NW, image=self.photo)
            
            # 情報を更新
            filename = os.path.basename(image_path)
            display_mode = "Cropped Smile" if (self.crop_smile and cropped_smile_img is not None) else "Bounding Box" if (self.show_bounding_boxes and smile_score >= self.min_smile_threshold) else "Original"
            self.image_info_label.config(
                text=f"File: {filename} | Smile: {smile_score:.1f}% | Faces: {face_count} | Display: {display_mode} | {self.current_index + 1}/{len(self.image_list)}"
            )
            
            # Spoutにフレームを送信
            # if self.streaming_enabled and self.streaming_manager.is_streaming: # ストリーミング機能を削除
            #     self.send_frame_to_streaming(processed_img if processed_img is not None else cv2.imread(image_path)) # ストリーミング機能を削除
            
        except Exception as e:
            print(f"Image display error: {e}")
    
    def toggle_slideshow(self):
        """スライドショーの開始/停止を切り替え"""
        if not self.image_list:
            messagebox.showwarning("Warning", "No images to display")
            return
        
        if self.is_playing:
            self.stop_slideshow()
        else:
            self.start_slideshow()
    
    def start_slideshow(self):
        """スライドショーを開始"""
        if not self.is_playing:
            self.is_playing = True
            self.play_button.config(text="⏸ Pause")
            self.slide_interval = self.interval_var.get()
            self.slideshow_thread = threading.Thread(target=self._slideshow_loop, daemon=True)
            self.slideshow_thread.start()
            self.log_message("Slideshow started")
    
    def stop_slideshow(self):
        """スライドショーを停止"""
        self.is_playing = False
        self.play_button.config(text="▶ Start")
        self.log_message("Slideshow stopped")
    
    def _slideshow_loop(self):
        """スライドショーループ"""
        while self.is_playing:
            time.sleep(self.slide_interval)
            if self.is_playing:
                self.root.after(0, self.next_image)
    
    def next_image(self):
        """次の画像に移動"""
        if self.image_list:
            self.current_index = (self.current_index + 1) % len(self.image_list)
            self.display_current_image()
    
    def previous_image(self):
        """前の画像に移動"""
        if self.image_list:
            self.current_index = (self.current_index - 1) % len(self.image_list)
            self.display_current_image()
    
    def on_canvas_resize(self, event):
        """キャンバスリサイズ時の処理"""
        if self.image_list:
            self.display_current_image()

    def start_animations(self):
        """アニメーションを開始"""
        self.animate_pulse()
        self.animate_gradient()
    
    def animate_pulse(self):
        """パルスアニメーション"""
        self.pulse_animation += 0.1
        if self.pulse_animation > 2 * math.pi:
            self.pulse_animation = 0
        
        # 分析ボタンのパルス効果
        if hasattr(self, 'analyze_button') and self.analyze_button:
            pulse_intensity = abs(math.sin(self.pulse_animation))
            if self.is_analyzing:
                # 分析中のパルス効果
                color = self.interpolate_color(self.colors['success'], self.colors['accent'], pulse_intensity)
                self.analyze_button.configure(style='Success.TButton')
        
        self.root.after(50, self.animate_pulse)
    
    def animate_gradient(self):
        """グラデーションアニメーション"""
        self.animation_frames += 1
        if self.animation_frames > 360:
            self.animation_frames = 0
        
        # ヘッダーのグラデーション効果
        if hasattr(self, 'status_label') and self.status_label:
            gradient_pos = (math.sin(math.radians(self.animation_frames)) + 1) / 2
            color = self.interpolate_color(self.colors['gradient_start'], self.colors['gradient_end'], gradient_pos)
            # ステータスラベルの色を動的に変更（実装は簡略化）
        
        self.root.after(100, self.animate_gradient)
    
    def interpolate_color(self, color1, color2, factor):
        """2つの色を補間"""
        # 16進数カラーコードをRGBに変換
        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip('#')
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
        def rgb_to_hex(rgb):
            return '#{:02x}{:02x}{:02x}'.format(int(rgb[0]), int(rgb[1]), int(rgb[2]))
        
        rgb1 = hex_to_rgb(color1)
        rgb2 = hex_to_rgb(color2)
        
        interpolated = tuple(rgb1[i] + (rgb2[i] - rgb1[i]) * factor for i in range(3))
        return rgb_to_hex(interpolated)
    
    def create_rounded_rectangle(self, canvas, x1, y1, x2, y2, radius=10, **kwargs):
        """角丸の四角形を作成"""
        points = [
            x1 + radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y1 + radius,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y1 + radius,
            x1, y1
        ]
        return canvas.create_polygon(points, smooth=True, **kwargs)

def main():
    """メイン関数"""
    root = tk.Tk()
    app = SmileSlideshowGUI(root)
    
    # キャンバスリサイズイベントをバインド
    app.canvas.bind('<Configure>', app.on_canvas_resize)
    
    root.mainloop()

if __name__ == "__main__":
    main() 