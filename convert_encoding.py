#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""BATファイルをShift-JISに変換するスクリプト"""

import sys

bat_files = [
    'start_alexa_llm.bat',
    'start_alexa_llm_full.bat',
    'stop_alexa_llm.bat',
    'check_ngrok_url.bat'
]

for bat_file in bat_files:
    try:
        # UTF-8で読み込み（改行コードを保持）
        with open(bat_file, 'r', encoding='utf-8', newline='') as f:
            content = f.read()

        # Shift-JISで表現できない文字を置き換え
        content = content.replace('✓', '[OK]')
        content = content.replace('×', '[X]')
        content = content.replace('→', '->')

        # 改行コードをCRLFに統一
        content = content.replace('\r\n', '\n').replace('\r', '\n').replace('\n', '\r\n')

        # Shift-JISで書き込み（改行コードCRLF）
        with open(bat_file, 'w', encoding='shift_jis', newline='') as f:
            f.write(content)

        print(f'[OK] {bat_file} を Shift-JIS (CRLF) に変換しました')
    except FileNotFoundError:
        print(f'[X] {bat_file} が見つかりません')
    except Exception as e:
        print(f'[X] {bat_file} の変換に失敗: {e}')

print('\n変換完了！batファイルを再実行してください。')
