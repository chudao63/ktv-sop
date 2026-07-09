
---

# Cài thành app (PWA)

## Đưa lên GitHub Pages
Tôi chọn GitHub Pages: bạn đã có git, không tốn tiền, có HTTPS sẵn.
PWA **bắt buộc chạy trên HTTPS** — mở bằng `file://` sẽ không có service worker.

    cd ktv_sop
    git init && git add -A
    git commit -m "So tay KTV - ban nhap"
    git branch -M main
    git remote add origin https://github.com/<tài-khoản>/ktv-sop.git
    git push -u origin main

Trên GitHub: **Settings → Pages → Source: Deploy from a branch → main / (root) → Save.**
Vài phút sau có địa chỉ `https://<tài-khoản>.github.io/ktv-sop/`

Repo có mật khẩu trụ (`ref-mat-khau`) thì để **private**, và dùng Pages riêng tư
(cần GitHub Team) hoặc bỏ file đó khỏi bản phát hành.

## KTV cài lên điện thoại
1. Mở link bằng **Chrome** (Android) hoặc **Safari** (iOS).
2. Android: hiện thanh "Cài đặt ứng dụng" → bấm. iOS: nút Chia sẻ → **Thêm vào MH chính**.
3. Mở app, kéo xuống mục **Dùng offline**, bấm **Tải toàn bộ ảnh về máy** khi đang có wifi.

## Cách offline hoạt động
| Thứ | Khi nào tải | Mất sóng thì sao |
|---|---|---|
| `index.html` (61 KB, chữ của cả 11 SOP) | ngay lúc cài | đọc được đủ mọi bước |
| `img/` (139 ảnh, 6.4 MB) | khi mở SOP, hoặc bấm nút tải trước | ảnh chưa tải thì không hiện, chữ vẫn đủ dùng |

Nghĩa là **KTV chưa kịp tải ảnh vẫn làm được việc.** Ảnh là phần bổ trợ.

## Mỗi lần sửa nội dung
1. Sửa `_src/*.json`
2. Chạy `build.py`
3. **Đổi `VERSION` trong `sw.js`** — không đổi thì máy KTV vẫn giữ bản cũ
4. Commit, push. Máy KTV tự cập nhật ở lần mở kế tiếp có mạng.

---

# Quy trình làm việc với git

Branch: `AI_SOP_KTV`. `index.html` là **file sinh ra**, `.gitattributes` đã đánh dấu
`-diff -merge` nên git không hiện diff và không cố merge nó.

## Sửa nội dung một SOP
    # 1. sửa _src/sop-xx.json
    # 2. build lại
    python build.py
    # 3. nếu đổi nội dung mà KTV cần thấy ngay: đổi VERSION trong sw.js
    git add -A
    git commit -m "SOP 07: sua ty le shunt 1:300 -> 1:500"
    git push

Commit **theo từng SOP**, đừng gộp. Sau này phát hiện sai thì `git revert` được đúng cái đó.

## Khi conflict ở index.html
Đừng sửa tay, đừng đọc diff. Lấy bản nào cũng được rồi build lại:

    git checkout --ours index.html
    python build.py
    git add index.html

Conflict thật chỉ có thể nằm trong `_src/*.json` — đó mới là nguồn sự thật.

## Đừng làm
- **Không `git push --force`** trên branch này khi GitHub Pages đang trỏ vào nó.
  Muốn bỏ commit thì dùng `git revert`.
- **Không commit ảnh gốc chưa resize.** Ảnh vào git là vĩnh viễn, xoá sau cũng không nhẹ đi.
- **Không sửa trực tiếp `index.html`.** Lần build kế tiếp sẽ ghi đè.

## build.py có an toàn không
Có. Nó chỉ xoá thứ do chính nó sinh ra và giữ lại `.git`, `.gitattributes`,
`.gitignore`, `README.md`, `build.py`.
