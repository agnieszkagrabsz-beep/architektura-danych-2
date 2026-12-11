from pathlib import Path
import re

folder_pdf = Path(__file__).resolve().parent / "data" / "pdf"
zmien_nazwy = True

pliki = sorted(
    (plik for plik in folder_pdf.iterdir()
     if plik.is_file() and plik.suffix.lower() == ".pdf"),
    key=lambda plik: (plik.name.casefold(), plik.name),
)

if len(pliki) != 36:
    raise SystemExit(f"W folderze jest {len(pliki)} PDF-ów. Sprawdź, czy masz komplet 36.")

if any(re.match(r"^P\d{3}[_ -]", plik.name, re.IGNORECASE) for plik in pliki):
    raise SystemExit("Co najmniej jeden PDF ma już numer. Przywróć mu oryginalną nazwę i spróbuj ponownie.")

for numer, plik in enumerate(pliki, start=1):
    nowa_nazwa = f"P{numer:03d}_{plik.name}"
    print(f"{plik.name} → {nowa_nazwa}")

    if zmien_nazwy:
        plik.rename(plik.with_name(nowa_nazwa))