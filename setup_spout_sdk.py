#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Spout SDK Setup - Spout SDKのセットアップスクリプト
SmileSlide用のSpoutプロトコルを有効化するためのセットアップ

作者: AI Assistant
作成日: 2024
"""

import os
import sys
import urllib.request
import zipfile
import shutil
import logging
from pathlib import Path

def setup_logging():
    """ログ設定"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger(__name__)

def download_spout_sdk(logger):
    """Spout SDKをダウンロード"""
    try:
        # Spout SDKのダウンロードURL（正しいURL）
        spout_url = "https://github.com/leadedge/Spout2/releases/download/2.007.011/Spout2.007.011.zip"
        
        # 代替URL（Spout公式サイト）
        alternative_urls = [
            "https://spout.zeal.co/downloads/Spout2.007.011.zip",
            "https://github.com/leadedge/Spout2/releases/latest/download/Spout2.zip"
        ]
        
        # ダウンロード先ディレクトリ
        download_dir = Path("downloads")
        download_dir.mkdir(exist_ok=True)
        
        zip_path = download_dir / "Spout2.zip"
        
        # メインURLから試行
        urls_to_try = [spout_url] + alternative_urls
        
        for url in urls_to_try:
            try:
                logger.info(f"Spout SDKをダウンロード中...")
                logger.info(f"URL: {url}")
                
                # ダウンロード
                urllib.request.urlretrieve(url, zip_path)
                
                logger.info(f"ダウンロード完了: {zip_path}")
                return zip_path
                
            except Exception as e:
                logger.warning(f"URL {url} でのダウンロードに失敗: {e}")
                continue
        
        logger.error("すべてのURLでのダウンロードに失敗しました")
        return None
        
    except Exception as e:
        logger.error(f"Spout SDKのダウンロードに失敗: {e}")
        return None

def extract_spout_sdk(zip_path, logger):
    """Spout SDKを展開"""
    try:
        # 展開先ディレクトリ
        extract_dir = Path("spout_sdk")
        if extract_dir.exists():
            shutil.rmtree(extract_dir)
        extract_dir.mkdir()
        
        logger.info("Spout SDKを展開中...")
        
        # ZIPファイルを展開
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        logger.info(f"展開完了: {extract_dir}")
        return extract_dir
        
    except Exception as e:
        logger.error(f"Spout SDKの展開に失敗: {e}")
        return None

def install_spout_files(extract_dir, logger):
    """Spoutファイルをインストール"""
    try:
        # 必要なファイルを探す
        dll_files = []
        for root, dirs, files in os.walk(extract_dir):
            for file in files:
                if file.lower() in ['spoutlibrary.dll', 'spout2.dll']:
                    dll_files.append(Path(root) / file)
        
        if not dll_files:
            logger.error("SpoutLibrary.dllが見つかりません")
            return False
        
        # システムディレクトリにコピー
        system32 = Path(os.environ.get('SystemRoot', 'C:\\Windows')) / 'System32'
        syswow64 = Path(os.environ.get('SystemRoot', 'C:\\Windows')) / 'SysWOW64'
        
        for dll_file in dll_files:
            try:
                # 64bitシステムの場合
                if system32.exists():
                    shutil.copy2(dll_file, system32 / dll_file.name)
                    logger.info(f"コピー完了: {system32 / dll_file.name}")
                
                # 32bitシステムの場合
                if syswow64.exists():
                    shutil.copy2(dll_file, syswow64 / dll_file.name)
                    logger.info(f"コピー完了: {syswow64 / dll_file.name}")
                
                # 現在のディレクトリにもコピー
                shutil.copy2(dll_file, Path.cwd() / dll_file.name)
                logger.info(f"コピー完了: {Path.cwd() / dll_file.name}")
                
            except Exception as e:
                logger.warning(f"ファイルコピーに失敗: {dll_file} - {e}")
        
        return True
        
    except Exception as e:
        logger.error(f"Spoutファイルのインストールに失敗: {e}")
        return False

def test_spout_installation(logger):
    """Spoutインストールをテスト"""
    try:
        import ctypes
        
        # SpoutLibrary.dllを読み込みテスト
        try:
            spout_dll = ctypes.CDLL("SpoutLibrary.dll")
            logger.info("✅ Spout SDKのインストールが成功しました")
            return True
        except Exception as e:
            logger.error(f"❌ Spout SDKの読み込みに失敗: {e}")
            return False
            
    except Exception as e:
        logger.error(f"Spoutテストに失敗: {e}")
        return False

def main():
    """メイン関数"""
    logger = setup_logging()
    
    print("🎥 Spout SDK Setup - SmileSlide")
    print("=" * 50)
    
    # 1. Spout SDKをダウンロード
    zip_path = download_spout_sdk(logger)
    if not zip_path:
        logger.error("Spout SDKのダウンロードに失敗しました")
        return False
    
    # 2. Spout SDKを展開
    extract_dir = extract_spout_sdk(zip_path, logger)
    if not extract_dir:
        logger.error("Spout SDKの展開に失敗しました")
        return False
    
    # 3. Spoutファイルをインストール
    if not install_spout_files(extract_dir, logger):
        logger.error("Spoutファイルのインストールに失敗しました")
        return False
    
    # 4. インストールをテスト
    if test_spout_installation(logger):
        logger.info("🎉 Spout SDKのセットアップが完了しました")
        logger.info("SmileSlideを再起動してSpoutプロトコルをお試しください")
        return True
    else:
        logger.error("Spout SDKのセットアップに失敗しました")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 