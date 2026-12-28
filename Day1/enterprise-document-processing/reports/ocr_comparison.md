# OCR Comparison (First Half Task 2)

Sample stand-in scanned PDF: `examples/scanned.pdf` (image-only pages,
no text layer). Page 1 compared against the known original text in
`examples/scanned_original.txt`.

## Normal extraction (PyMuPDF)

0 characters - the page has no text layer, so
`extract_text` falls back to OCR (page has fewer than 20 characters).

## Original text

```text
Office Notice
The office will remain closed on Friday for maintenance work.
All employees should work from home on that day.
The IT team will upgrade the network switches during the closure.
Please save your work and shut down your computers on Thursday evening.
Normal office hours will resume on Monday morning at nine.
Contact the facilities team if you have any questions.
```

## OCR text (pdf2image + pytesseract, lang="eng", 300 DPI)

```text
Office Notice

The office will remain closed on Friday for maintenance work.

All employees should work from home on that day.

The IT team will upgrade the network switches during the closure.
Please save your work and shut down your computers on Thursday
Normal office hours will resume on Monday morning at nine.

Contact the facilities team if you have any questions.
```

## Accuracy

Word-match accuracy (difflib over normalised words): **99.2%**

## Bonus: Tamil/English mixed page (lang="eng+tam")

```text
Welcome to the Chennai office
வணக்கம்‌ நண்பர்களே
The meeting starts at ten in the morning

நன்றி
```

## Why OCR can fail, and how to improve it

1. **Low resolution / blurry scans** - small or blurred characters are
   misread (for example `rn` read as `m`). Improve by scanning at
   300 DPI or higher and rendering pages at a higher DPI before OCR.
2. **Skewed or rotated pages** - tilted text breaks line detection.
   Improve with deskewing/rotation correction and by cropping borders
   and noise before running OCR.
3. **Wrong language data** - Tamil text read with only `eng` data comes
   out as garbage. Improve by installing the right language packs and
   passing them, for example `lang="eng+tam"` for Tamil/English pages.
   Low contrast and shadows also hurt; thresholding/binarisation helps.
