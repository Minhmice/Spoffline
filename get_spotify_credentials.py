#!/usr/bin/env python3
"""
Mở Spotify Developer Dashboard để bạn đăng nhập, tạo app, lấy Client ID và Secret.
Sau khi dán vào đây, script ghi ra file .env để spotdl tải được (tránh rate limit).
"""

import webbrowser
from pathlib import Path

DASHBOARD_URL = "https://developer.spotify.com/dashboard"
CREATE_APP_URL = "https://developer.spotify.com/dashboard/create"

def main():
    print("Bước 1: Mở Spotify Developer Dashboard...")
    webbrowser.open(DASHBOARD_URL)
    print("   -> Đăng nhập bằng tài khoản Spotify của bạn (nếu chưa).")
    print("   -> Bấm 'Create app', đặt tên + mô tả bất kỳ.")
    print("   -> Ở Redirect URIs: xóa example, thêm đúng URI sau rồi bấm Add:")
    print("      http://127.0.0.1:9900/")
    print("   -> Tick 'I agree with Developer Terms of Service', bấm Save.")
    print("   -> Vào app vừa tạo, bấm 'Settings', copy 'Client ID' và 'Client secret'.\n")

    client_id = input("Bước 2: Dán Client ID vào đây: ").strip()
    client_secret = input("Bước 3: Dán Client secret vào đây: ").strip()

    if not client_id or not client_secret:
        print("Thiếu Client ID hoặc Client secret. Thoát.")
        return 1

    cwd = Path.cwd()
    env_path = cwd / ".env"
    lines = [
        "# Spotify app credentials (tạo tại https://developer.spotify.com/dashboard)",
        f"SPOTIFY_CLIENT_ID={client_id}",
        f"SPOTIFY_CLIENT_SECRET={client_secret}",
    ]
    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nĐã ghi credentials vào: {env_path}")
    print("Giờ chạy tải album từ thư mục này (spotdl sẽ tự đọc .env):")
    print('  .venv\\Scripts\\spotdl.exe download example-album.md --audio piped --output "{album}/{track-number}. {title} - {artists}.{output-ext}"')
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
