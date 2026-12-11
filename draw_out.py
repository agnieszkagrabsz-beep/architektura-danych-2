from pathlib import Path

from pypdf import PdfReader

folder_data = Path(__file__).resolve().parent / "data"
folder_pdf = folder_data / "pdf"
folder_tekst = folder_data / "raw_text"

tylko_brownie = False

pliki_pdf = sorted(
    plik for plik in folder_pdf.iterdir()
    if plik.is_file() and plik.suffix.lower() == ".pdf"
)

if tylko_brownie:
    pliki_pdf = [
        plik for plik in pliki_pdf
        if "brownie" in plik.stem.casefold()
        and "bez cukru" in plik.stem.casefold().replace("_", " ")
    ]

if not pliki_pdf:
    raise SystemExit("Nie znaleziono pasującego PDF-u w data/pdf. Sprawdź nazwę pliku.")

folder_tekst.mkdir(exist_ok=True)

for pdf in pliki_pdf:
    czytnik = PdfReader(pdf)
    strony = [strona.extract_text() or "" for strona in czytnik.pages]
    tekst = "\n\n".join(strony).strip()

    if not tekst:
        print(f"Brak tekstu do odczytania: {pdf.name}")
        continue

    identyfikator = pdf.stem.split("_", maxsplit=1)[0]
    wynik = folder_tekst / f"{identyfikator}.txt"
    wynik.write_text(tekst, encoding="utf-8")

    print(f"{pdf.name} → {wynik.name} ({len(tekst)} znaków)")