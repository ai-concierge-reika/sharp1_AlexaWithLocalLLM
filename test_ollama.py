#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ollama 動作確認スクリプト
ローカルLLMが正常に動作しているかテストします
"""

import requests
import time
import json
from config import OLLAMA_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT

def test_ollama_connection():
    """Ollama サーバーへの接続をテスト"""
    print("=" * 50)
    print("Ollama 接続テスト開始")
    print("=" * 50)

    try:
        # Ollama のバージョン情報を取得
        response = requests.get(f"{OLLAMA_URL}/api/version", timeout=5)
        if response.status_code == 200:
            print(f"✓ Ollama サーバーに接続成功")
            print(f"  URL: {OLLAMA_URL}")
            return True
        else:
            print(f"✗ 接続失敗: ステータスコード {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"✗ Ollama サーバーに接続できません")
        print(f"  URL: {OLLAMA_URL}")
        print(f"  確認事項:")
        print(f"    1. Ollama が起動しているか確認してください")
        print(f"    2. コマンド: ollama serve")
        return False
    except Exception as e:
        print(f"✗ エラー発生: {e}")
        return False

def test_ollama_models():
    """インストール済みモデルの確認"""
    print("\n" + "=" * 50)
    print("インストール済みモデルの確認")
    print("=" * 50)

    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            data = response.json()
            models = data.get('models', [])

            if not models:
                print("✗ モデルがインストールされていません")
                print("\n推奨モデルのインストール方法:")
                print("  ollama pull llama3.1:8b")
                print("  または")
                print("  ollama pull gemma2:9b")
                return False

            print(f"✓ {len(models)} 個のモデルがインストールされています:\n")
            for model in models:
                name = model.get('name', 'Unknown')
                size = model.get('size', 0) / (1024**3)  # GB に変換
                print(f"  - {name} ({size:.2f} GB)")

            # 設定されたモデルが存在するか確認
            model_names = [m.get('name') for m in models]
            if OLLAMA_MODEL in model_names:
                print(f"\n✓ 設定されたモデル '{OLLAMA_MODEL}' が見つかりました")
                return True
            else:
                print(f"\n✗ 設定されたモデル '{OLLAMA_MODEL}' が見つかりません")
                print(f"\nインストール方法:")
                print(f"  ollama pull {OLLAMA_MODEL}")
                return False
        else:
            print(f"✗ モデル一覧の取得に失敗: ステータスコード {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ エラー発生: {e}")
        return False

def test_ollama_generate():
    """簡単な質問応答テスト"""
    print("\n" + "=" * 50)
    print("質問応答テスト")
    print("=" * 50)

    test_prompt = "こんにちは。簡単な自己紹介をしてください。"
    print(f"\nテスト質問: {test_prompt}")
    print("\n生成中...", end="", flush=True)

    try:
        start_time = time.time()

        # Ollama API にリクエスト
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": test_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 150
                }
            },
            timeout=OLLAMA_TIMEOUT
        )

        elapsed_time = time.time() - start_time

        if response.status_code == 200:
            data = response.json()
            answer = data.get('response', '').strip()

            print(f"\n\n✓ 応答成功 (応答時間: {elapsed_time:.2f}秒)")
            print("\n【AI の応答】")
            print("-" * 50)
            print(answer)
            print("-" * 50)

            # 応答時間の評価
            if elapsed_time < 5:
                print(f"\n✓ 応答速度: 良好 ({elapsed_time:.2f}秒)")
            elif elapsed_time < 8:
                print(f"\n⚠ 応答速度: やや遅い ({elapsed_time:.2f}秒)")
            else:
                print(f"\n✗ 応答速度: 遅い ({elapsed_time:.2f}秒)")
                print("  Alexa のタイムアウト (8秒) に近いです")
                print("  より軽量なモデルの使用を検討してください")

            return True
        else:
            print(f"\n✗ 応答生成に失敗: ステータスコード {response.status_code}")
            print(f"レスポンス: {response.text}")
            return False

    except requests.exceptions.Timeout:
        print(f"\n✗ タイムアウト ({OLLAMA_TIMEOUT}秒)")
        print("  モデルが大きすぎる可能性があります")
        return False
    except Exception as e:
        print(f"\n✗ エラー発生: {e}")
        return False

def test_conversation():
    """会話形式のテスト（複数ターン）"""
    print("\n" + "=" * 50)
    print("会話形式テスト")
    print("=" * 50)

    conversation = [
        "今日の天気を教えて",
        "ありがとう"
    ]

    print("\n※ このテストでは会話履歴機能をテストします\n")

    messages = []

    for i, user_msg in enumerate(conversation, 1):
        print(f"\n【ターン {i}】")
        print(f"ユーザー: {user_msg}")
        print("AI: ", end="", flush=True)

        try:
            # 会話履歴を含めたプロンプトを作成
            full_prompt = "\n".join([
                f"User: {msg['user']}\nAssistant: {msg['assistant']}"
                for msg in messages
            ])
            if full_prompt:
                full_prompt += f"\nUser: {user_msg}\nAssistant: "
            else:
                full_prompt = f"User: {user_msg}\nAssistant: "

            response = requests.post(
                f"{OLLAMA_URL}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "num_predict": 100
                    }
                },
                timeout=OLLAMA_TIMEOUT
            )

            if response.status_code == 200:
                data = response.json()
                ai_response = data.get('response', '').strip()
                print(ai_response)

                # 会話履歴に追加
                messages.append({
                    'user': user_msg,
                    'assistant': ai_response
                })
            else:
                print(f"エラー: {response.status_code}")
                return False

        except Exception as e:
            print(f"エラー: {e}")
            return False

    print("\n✓ 会話形式テスト完了")
    return True

def main():
    """メインテスト実行"""
    print("\n")
    print("╔" + "=" * 48 + "╗")
    print("║" + " " * 12 + "Ollama テストスイート" + " " * 14 + "║")
    print("╚" + "=" * 48 + "╝")
    print(f"\n設定情報:")
    print(f"  Ollama URL: {OLLAMA_URL}")
    print(f"  モデル: {OLLAMA_MODEL}")
    print(f"  タイムアウト: {OLLAMA_TIMEOUT}秒\n")

    # テスト実行
    results = []

    # 1. 接続テスト
    results.append(("接続テスト", test_ollama_connection()))

    if not results[0][1]:
        print("\n" + "=" * 50)
        print("テスト中断: Ollama サーバーに接続できません")
        print("=" * 50)
        return

    # 2. モデル確認
    results.append(("モデル確認", test_ollama_models()))

    if not results[1][1]:
        print("\n" + "=" * 50)
        print("テスト中断: 必要なモデルがインストールされていません")
        print("=" * 50)
        return

    # 3. 質問応答テスト
    results.append(("質問応答テスト", test_ollama_generate()))

    # 4. 会話形式テスト
    results.append(("会話形式テスト", test_conversation()))

    # テスト結果サマリー
    print("\n\n" + "=" * 50)
    print("テスト結果サマリー")
    print("=" * 50)

    for test_name, result in results:
        status = "✓ 成功" if result else "✗ 失敗"
        print(f"  {test_name}: {status}")

    all_passed = all(result for _, result in results)

    if all_passed:
        print("\n" + "=" * 50)
        print("✓ すべてのテストが成功しました！")
        print("  Alexa スキルサーバーを起動する準備ができています")
        print("=" * 50)
    else:
        print("\n" + "=" * 50)
        print("✗ 一部のテストが失敗しました")
        print("  上記のエラーメッセージを確認して修正してください")
        print("=" * 50)

if __name__ == "__main__":
    main()
