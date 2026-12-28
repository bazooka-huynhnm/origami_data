# instructions

Text hướng dẫn từng bước cho ảnh trong `images/`.

- `instructions.json`: dữ liệu gộp. `origami.<product|christmas|3d>.<mẫu>` và `kirigami.<mẫu>` là danh sách `{step, text}`; `step` trùng số trong tên ảnh (`images/<nguồn>/<mẫu>_<step>.webp`). `text` là map theo ngôn ngữ của app: `{"en", "vi", "de", "es", "fr", "hi", "it"}`. App iOS/Android đọc file này trực tiếp từ GitHub; thiếu ngôn ngữ nào thì app lấy `en`.
- `origami/`, `kirigami/`: cùng nội dung dạng markdown, mỗi mẫu một file (`<nguồn>__<mẫu>.md` cho origami).

Text do model viết từ ảnh 512px, ngắn và mang tính tượng trưng, chưa duyệt từng câu.

Bản `vi` là gốc; 6 ngôn ngữ còn lại được dịch máy từ `vi`. Các file `.md` vẫn chỉ có tiếng Việt.

Trong `product` có 74 mẫu truyền thống (1559 bước) thêm sau: ảnh ở `images/product/<mẫu>_<bước>.webp`, bản vector ở `redraw/<mẫu>/svg/<mẫu>_step_NN.svg`, text mô tả hình vẽ lại, kể cả màu giấy.
