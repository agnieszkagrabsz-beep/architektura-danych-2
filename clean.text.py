from pathlib import Path
import re

data = Path(__file__).resolve().parent / "data"
pliki = sorted((data / "raw_text").glob("*.txt"))

if not pliki:
    raise SystemExit("Najpierw uruchom draw_out.py, aby utworzyć pliki w data/raw_text.")

folder_wynikowy = data / "clean"
folder_wynikowy.mkdir(exist_ok=True)

linie_do_usuniecia = {
    "Ania Gotuje",
    "Tylko najlepsze przepisy",
    "Ustawienia dotyczące prywatności i plików cookie",
    "Smacznego.",
    "Dziękuję za wspólne gotowanie.",
    "Będzie mi miło jeżeli dodasz komentarz ze zdjęciem. Ania",
}
data_wydruku = re.compile(
    r"\d{1,2}\.\d{1,2}\.\d{4},\s+\d{1,2}:\d{2}\s+.+\|\s*AniaGotuje\.pl"
)
adres_z_numerem_strony = re.compile(
    r"https://aniagotuje\.pl/\S+\s+\d+/\d+"
)

for plik in pliki:
    zachowane_linie = []

    for linia in plik.read_text(encoding="utf-8").splitlines():
        linia = linia.replace("\u00a0", " ").strip()

        if (
            linia in linie_do_usuniecia
            or linia.startswith("Zarządzana przez Google. Zgodność z zasadami TCF")
            or data_wydruku.fullmatch(linia)
            or adres_z_numerem_strony.fullmatch(linia)
        ):
            continue

        zachowane_linie.append(linia)

    tekst = re.sub(r"\n{3,}", "\n\n", "\n".join(zachowane_linie)).strip()
    (folder_wynikowy / plik.name).write_text(tekst + "\n", encoding="utf-8")

print(f"Zapisano {len(pliki)} plików w data/clean.")