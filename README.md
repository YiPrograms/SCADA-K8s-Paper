# IEEE 論文來源

- `main.tex`：論文主文件；`main.pdf`：編譯結果。
- `references.bib`：參考文獻。
- `IEEEtran.cls`、`IEEEtran.bst`：IEEE 官方排版與文獻格式。
- `figures/`：正文使用的 9 張 PDF 圖片。
- `figure_sources/`：產圖程式、4 份 Draw.io 原始檔及實驗摘要資料。

## 編譯與打包

- `make`：用 pdfLaTeX 與 BibTeX 編譯。
- `make clean`：清除編譯暫存，保留 PDF。
- `make figures`：重新產圖，需要 Python、NumPy、Matplotlib。
- `make source`：在上一層產生 `Submission.zip`，可直接匯入 Overleaf。
- `make sync-overleaf`：自動讀取 `.env`（已加入 `.gitignore`）中的 `OVERLEAF_TOKEN`，透過暫存目錄僅同步 `main.tex`、`references.bib`、`IEEEtran.cls`/`bst` 與 `figures/*.pdf` 至 Overleaf。

Overleaf 主文件選 `main.tex`，編譯器選 **pdfLaTeX**。
來源包不含已編譯的主文件 PDF 或暫存檔。
