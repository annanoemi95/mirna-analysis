import re

log_file = "download_log.txt"
output_file = "failed_downloads_report.txt"

try:
    with open(log_file, "r") as f:
        lines = f.readlines()
        
    rejected_length = []
    api_errors = []
    current_gene = None

    for line in lines:
        line = line.strip()
        if line.startswith("[FASTA] Elaborazione gene:"):
            current_gene = line.split(":")[-1].strip()
        elif "differisce troppo in lunghezza" in line:
            # E.g. [!] Trascritto selezionato per Pan_paniscus differisce troppo in lunghezza dal canonico umano (Diff 1385 > 1000). Nessun download.
            match = re.search(r"per (.*?) differisce.*Diff (\d+) >", line)
            if match:
                species = match.group(1)
                diff = match.group(2)
                rejected_length.append(f"Gene: {current_gene} | Specie: {species} | Differenza: {diff} bp")
        elif "[!] Errore" in line and current_gene:
            # E.g. [!] Errore nella ricerca specie Ovis_aries per ADAMTS4: 400 Client Error...
            api_errors.append(f"Gene: {current_gene} | {line.replace('  [!] ', '')}")

    with open(output_file, "w") as out:
        out.write("REPORT DOWNLOAD FALLITI\n")
        out.write("=======================\n\n")
        
        out.write(f"1. TRASCRITTI SCARTATI PER LUNGHEZZA ECCEDENTE (>1000 bp) - Totale: {len(rejected_length)}\n")
        out.write("-" * 80 + "\n")
        for item in rejected_length:
            out.write(item + "\n")
            
        out.write("\n\n")
        
        out.write(f"2. ERRORI API / TRASCRITTI NON TROVATI - Totale: {len(api_errors)}\n")
        out.write("-" * 80 + "\n")
        for item in api_errors:
            out.write(item + "\n")

    print(f"Report generato con successo in: {output_file}")

except Exception as e:
    print(f"Errore durante l'analisi del log: {e}")
