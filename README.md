# ContextScribe - Style-Aware AI Writing Assistant

**ContextScribe** adalah AI Writing Assistant yang berfokus pada pemahaman dan replikasi **Gaya Penulisan (Style)**. Aplikasi ini tidak hanya menulis konten, tetapi juga memahami *bagaimana* konten tersebut ditulis.

## Fitur Utama

-   **Style Extraction**: Menganalisis teks → membuat "Profil Gaya" (Tone, Voice, Vocabulary, dll).
-   **Style-Aware Generation**: Menulis konten baru berdasarkan profil gaya.
-   **Style Blending**: Menggabungkan dua gaya (Contoh: Gaya Anda + Gaya Tere Liye).
-   **Famous Author Library**: Profil gaya penulis terkenal siap pakai.
-   **Style Memory**: Simpan dan gunakan kembali profil gaya.
-   **Output Quality Analysis**: Skor kemiripan gaya hasil generate.

## Quick Start

```bash
# Clone & Install
git clone https://github.com/DoramiDoraNobi/ContextScribe.git
cd ContextScribe
pip install -r requirements.txt

# Setup API Key
cp .env.example .env
# Edit .env dan isi OPENROUTER_API_KEY
```

## CLI Usage

```bash
# List available styles
python cli.py list-styles

# Extract your style from a file
python cli.py extract --file my_writing.txt --save-as "my_style"

# Generate with a pre-built author style
python cli.py generate --style tere_liye --topic "Belajar pemrograman"

# Blend your style with an author
python cli.py blend --style-a my_style --style-b raditya_dika --topic "Pengalaman kerja pertama"
```

## Pre-built Author Styles

| Nama | Karakteristik |
|------|---------------|
| `tere_liye` | Melancholic, reflective, nature metaphors |
| `raditya_dika` | Humorous, self-deprecating, conversational |
| `ernest_hemingway` | Stoic, minimalist, "iceberg theory" |

## Project Structure

```
ContextScribe/
├── cli.py                  # Command-line interface
├── main.py                 # Demo script
├── core/
│   ├── extractor.py        # Style extraction
│   ├── generator.py        # Style-aware generation
│   ├── style_profile.py    # Profile model + save/load
│   ├── blending_config.py  # Granular blending controls
│   └── analyzer.py         # Output quality scoring
├── prompts/                # LLM prompt templates
├── library/authors/        # Pre-built author profiles
└── storage/                # User-saved profiles
```

## Tech Stack

- **Python 3.10+**
- **LangChain** (LLM orchestration)
- **OpenRouter** (Model inference)
- **Pydantic** (Data validation)

## License

MIT License
