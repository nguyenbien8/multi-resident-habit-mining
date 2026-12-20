# Mã nguồn LaTeX của bản v1

Thư mục này thuộc **bản v1**, gói bàn giao là `v1/khoa_luan_v1_overleaf.zip`. Báo cáo hiện tại là bản v2, xem [`v2/`](../v2/README.md).

## Biên dịch trên Overleaf

1. Overleaf: **New Project → Upload Project** → chọn tệp `.zip` trong thư mục `v1/`.
2. **Menu → Settings**: Compiler = **pdfLaTeX**, Main document = `main.tex`.
3. Bấm **Recompile** (Overleaf tự chạy BibTeX cho tài liệu tham khảo).

| Tệp / thư mục | Nội dung |
|---|---|
| `main.tex` | Tệp chính |
| `frontmatter/` | Bìa, lời cảm ơn, lời cam đoan, tóm tắt, từ viết tắt |
| `chapters/` | Chương 1–5 và phụ lục |
| `figures/`, `tables/` | **Tự sinh** bằng `python -m mrhabits.cli figures`; không sửa tay |
| `references.bib` | Tài liệu tham khảo |

Logo trường có sẵn ở `figures/uet_logo.png`, dùng trên bìa (`frontmatter/cover.tex`).
