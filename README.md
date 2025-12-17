# ContextScribe - Style-Aware AI Writing Assistant (PoC)

**ContextScribe** adalah Proof of Concept (PoC) untuk asisten penulisan berbasis AI yang berfokus pada **Gaya Penulisan (Style)**. Aplikasi ini tidak hanya menulis konten, tetapi juga memahami *bagaimana* konten tersebut ditulis dan dapat meniru atau menggabungkan gaya penulisan yang berbeda.

Dibangun menggunakan **Langchain** dan **OpenRouter** (mendukung model seperti DeepSeek R1T2 Chimera).

## Fitur Utama

-   **Style Extraction**: Menganalisis teks dan membuat "Profil Gaya" (Tone, Voice, Sentence Structure, dll).
-   **Style-Aware Generation**: Menulis konten baru berdasarkan profil gaya yang diekstrak.
-   **Style Blending**: Menggabungkan dua gaya penulisan menjadi satu (Contoh: Gaya Tulisan Anda + Gaya Tere Liye).
-   **Negative Constraints**: Filter otomatis untuk mencegah bahasa AI yang kaku, berlebihan, atau terlalu berbunga-bunga.

## Cara Menggunakan

### 1. Persiapan Lingkungan

Pastikan Python 3.10+ sudah terinstall.

```bash
# Clone repository
git clone https://github.com/DoramiDoraNobi/ContextScribe.git
cd ContextScribe

# Install dependencies
pip install -r requirements.txt
```

### 2. Konfigurasi API Key

Anda memerlukan API Key dari [OpenRouter](https://openrouter.ai/).

1.  Copy file `.env.example` menjadi `.env`.
2.  Isi `OPENROUTER_API_KEY` Anda di file `.env`.

```bash
cp .env.example .env
```

### 3. Masukkan Gaya Tulisan Anda (Opsional)

Ingin mencampur gaya tulisan Anda sendiri?
1.  Buka/Buat file `my_writing.txt` di root folder.
2.  Paste contoh tulisan Anda (paragraf, blog post, chat) ke dalamnya.

### 4. Jalankan Demo

Jalankan script utama untuk melihat demonstrasi ekstraksi dan blending:

```bash
python main.py
```

## Struktur Project

-   `main.py`: Script utama untuk demo.
-   `core/`: Logika inti (Extractor, Generator, Style Profile).
-   `prompts/`: Template prompt untuk AI (System Instructions).
-   `my_writing.txt`: File input untuk sampel tulisan user.

## Lisensi

Project ini adalah Proof of Concept untuk tujuan eksperimental.
