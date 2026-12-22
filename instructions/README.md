# instructions

Text hướng dẫn từng bước cho ảnh trong `images/`.

- `instructions.json`: dữ liệu gộp. `origami.<product|christmas|3d>.<mẫu>` và `kirigami.<mẫu>` là danh sách `{step, text}`; `step` trùng số trong tên ảnh (`images/<nguồn>/<mẫu>_<step>.webp`).
- `origami/`, `kirigami/`: cùng nội dung dạng markdown, mỗi mẫu một file (`<nguồn>__<mẫu>.md` cho origami).

Text do model viết từ ảnh 512px, ngắn và mang tính tượng trưng, chưa duyệt từng câu.
