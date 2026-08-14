# Universal File Viewer

Python + PySide6 ile geliştirilen, dosya formatını tanımaya ve bilinmeyen dosyalarda bile içerik göstermeye odaklanan Windows masaüstü uygulaması.

## Şu an çalışan özellikler

- Dosya seçme ve drag & drop
- Dosya metadata bilgileri
- Magic-byte format tespiti
- ZIP tabanlı DOCX/XLSX/PPTX/JAR/APK ayrımı
- UTF-8 / UTF-16 / ASCII / fallback text görüntüleme
- Lazy/chunked Hex viewer
- Entropy ve printable-character analizi
- Bilinmeyen dosyalarda generic fallback

## Çalıştırma

```bash
pip install -r requirements.txt
python main.py
```

Program dosyaları çalıştırmaz; dosyaları okur ve analiz eder.
