---
name: pdf-tools
description: "Local PDF chores — merge, split (page ranges), compress — via Ghostscript. No uploads, no accounts, no watermark; safe for confidential documents (contracts, medical, financial). Use when the user asks to merge/combine PDFs, extract pages, shrink a PDF, or instead of pasting a PDF into an online tool. Triggers: 'merge these PDFs', 'compress this PDF', 'extract pages N-M', 'split pdf', 'shrink this pdf'."
argument-hint: "[merge|split|compress] <files...>"
---

# pdf-tools — local, private PDF chores

The website class (ihatepdf.cv et al.) solved convenience; this solves the same chores **locally**, so confidential documents never touch a browser tool. Backend is Ghostscript (`gs`, already installed). One script: `pdf`, in this directory.

## Commands

```bash
~/.claude/skills/pdf-tools/pdf merge out.pdf in1.pdf in2.pdf ...
~/.claude/skills/pdf-tools/pdf split in.pdf out.pdf FIRST LAST      # 1-based inclusive page range
~/.claude/skills/pdf-tools/pdf compress in.pdf out.pdf [screen|ebook|printer]   # default ebook
```

- `compress` levels: `screen` smallest/lossiest, `ebook` balanced (default), `printer` high quality.
- Output is verified non-empty; failures exit non-zero with the Ghostscript error.
- Not covered (use the website for non-confidential, or ask first): editing text, OCR, redaction, format conversion.

Provenance: steal-ladder 2026-08-31 (ihatepdf.cv + github.com/cu-sanjay/iHatePDF, MIT). Mechanism motive lifted; implementation original.
