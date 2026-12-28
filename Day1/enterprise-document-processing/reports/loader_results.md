# Unified Loader Results (Second Half Task 2)

Sample stand-in files from `examples/`, loaded with `load_document(path)` returning `{text, source, page_or_section}` items.

| File type | Items extracted | Time |
| --- | ---: | ---: |
| PDF | 12 | 0.015 s |
| DOCX | 22 | 0.034 s |
| XLSX | 470 | 0.144 s |
| HTML | 6 | 0.002 s |
| PPTX (bonus) | 3 | 0.099 s |

PPTX support is the bonus challenge (python-pptx).
Unsupported types raise a clear `ValueError` naming the supported types.
