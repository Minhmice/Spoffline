@echo off
REM Tải album từ example-album.md vào folder có tên album
REM Nếu gặp lỗi Spotify rate limit, tạo app tại https://developer.spotify.com/dashboard
REM rồi set 2 biến môi trường (PowerShell):
REM   $env:SPOTIFY_CLIENT_ID="your_client_id"
REM   $env:SPOTIFY_CLIENT_SECRET="your_client_secret"
cd /d "%~dp0"
.venv\Scripts\spotdl.exe download example-album.md --audio piped --output "{album}/{track-number}. {title} - {artists}.{output-ext}"
pause
