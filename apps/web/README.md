# spotDL Web App (Next.js)

Giao diện Next.js + Tailwind để tải nhạc từ Spotify, gọi API Python (spotdl web --api-only).

## Chạy

1. **Backend Python** (trong thư mục gốc repo):

   ```bash
   spotdl web --api-only
   ```

   API chạy tại `http://localhost:8800`.

2. **Frontend Next.js**:

   ```bash
   cd apps/web
   npm install
   npm run dev
   ```

   Mở http://localhost:3000.

3. (Tùy chọn) Tạo file `.env.local` trong `apps/web/`:

   ```
   NEXT_PUBLIC_SPOTDL_API_URL=http://localhost:8800
   ```

## Tính năng

- Dán link Spotify (album / playlist / track) → lấy danh sách bài.
- Tải từng bài hoặc "Tải tất cả".
- Panel **Log** ở dưới cùng hiển thị log từ backend (SSE).
- File lưu vào thư mục `web_output_dir` (mặc định `./downloads`) trên server; dùng link "Tải file" để tải về máy.
