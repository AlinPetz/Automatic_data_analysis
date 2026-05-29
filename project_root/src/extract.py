from pathlib import Path
import subprocess


def extract_selected_files(
    rar_dir,
    extract_dir
):

    rar_dir = Path(rar_dir)
    extract_dir = Path(extract_dir)

    extract_dir.mkdir(parents=True, exist_ok=True)

    print("RAR folder:", rar_dir)
    print("Extract folder:", extract_dir)

    # FIND LATEST RAR
    rar_files = list(rar_dir.glob("*.rar"))

    if not rar_files:
        raise FileNotFoundError("No .rar file found.")

    latest_rar = max(
        rar_files,
        key=lambda x: x.stat().st_mtime
    )

    print("Latest RAR:", latest_rar.name)

    # LOCATE 7-ZIP
    possible_7z_paths = [
        Path(r"C:\Program Files\7-Zip\7z.exe"),
        Path(r"C:\Program Files (x86)\7-Zip\7z.exe"),
    ]

    seven_zip = None

    for path in possible_7z_paths:

        if path.exists():
            seven_zip = path
            break

    if seven_zip is None:
        raise FileNotFoundError(
            "7z.exe not found. Check that 7-Zip is installed."
        )

    print("Using 7-Zip:", seven_zip)

    # LIST CONTENTS
    result = subprocess.run(
        [str(seven_zip), "l", str(latest_rar)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore"
    )

    print(result.stdout)

    # EXTRACT ONLY REQUIRED FILES
    target_keywords = [
        "Autovehicule_Marfuri",
        "Vehicule_Speciale"
    ]

    for keyword in target_keywords:

        command = [
            str(seven_zip),
            "e",
            str(latest_rar),
            f"*{keyword}*",
            f"-o{extract_dir}",
            "-y"
        ]

        print("\nExtracting:", keyword)

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore"
        )

        print(result.stdout)

        if result.stderr:
            print("Errors/warnings:")
            print(result.stderr)

    # FINAL FILE CHECK
    extracted_files = list(extract_dir.glob("*"))

    print("\nExtracted files:")

    for file in extracted_files:
        print(file.name)

    return extracted_files