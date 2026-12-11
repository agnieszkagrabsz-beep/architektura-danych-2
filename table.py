import csv
from pathlib import Path

folder_data = Path(__file__).resolve().parent / "data"
folder_pdf = folder_data / "pdf"

pliki = sorted(
    plik for plik in folder_pdf.iterdir()
    if plik.is_file() and plik.suffix.lower() == ".pdf"
)

with (folder_data / "dokumenty.csv").open(
    "x", encoding="utf-8-sig", newline=""
) as plik_csv:
    tabela = csv.writer(plik_csv, delimiter=";")
    tabela.writerow(["ID dokumentu", "Tytuł", "Nazwa pliku", "Źródło"])

    for pdf in pliki:
        identyfikator, tytul = pdf.stem.split("_", maxsplit=1)
        tabela.writerow([
            identyfikator,
            tytul.replace("_", " "),
            pdf.name,
            "",
        ])

print(f"Zapisano {len(pliki)} przepisów w data/dokumenty.csv")