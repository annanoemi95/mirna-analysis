import os
import sys
from pathlib import Path

try:
    from Bio import SeqIO
except ImportError:
    print("[ERRORE] La libreria Biopython non è installata nel tuo ambiente.")
    print("Per favore installala con: pip install biopython")
    sys.exit(1)

def report_fasta_lengths(base_dir="fasta_output"):
    """
    Legge tutti i file FASTA nelle sottocartelle per gene e ne riporta la lunghezza 
    in basi (bp) per ogni trascritto.
    """
    if not os.path.exists(base_dir):
        print(f"[ERRORE] La cartella '{base_dir}' non esiste.")
        print("Assicurati di aver prima scaricato i file con download_fastas.py.")
        return

    # Trova tutte le sottocartelle (geni)
    gene_dirs = [d for d in os.listdir(base_dir) if os.path.isdir(os.path.join(base_dir, d))]
    
    if not gene_dirs:
        print(f"[AVVISO] Nessuna sottocartella gene trovata in '{base_dir}'.")
        return

    print("--- Report Lunghezze Sequenze FASTA ---\n")
    
    for gene in sorted(gene_dirs):
        gene_path = os.path.join(base_dir, gene)
        fasta_files = list(Path(gene_path).glob("*.fasta"))
        
        if not fasta_files:
            continue
            
        print(f"=== {gene} ({len(fasta_files)} sequenze) ===")
        
        # Dizionario per mantenere le info e stamparle allineate
        lengths_info = []
        
        for f in fasta_files:
            filename = f.name
            
            # Estrae la specie per prettificare l'output
            if "human_canonical" in filename:
                species = "Homo_sapiens"
            else:
                parts = filename.replace(".fasta", "").split("_")
                # Il pattern è {gene}_{species}_{t_id}, saltiamo gen e t_id
                species = "_".join(parts[1:-1])

            try:
                for record in SeqIO.parse(f, "fasta"):
                    seq_len = len(record.seq)
                    lengths_info.append({
                        "species": species,
                        "id": record.id,
                        "length": seq_len
                    })
                    break # Solitamente abbiamo 1 sequenza per file qua
            except Exception as e:
                print(f"  [!] Errore lettura file {filename}: {e}")
                
        # Stampa ordina in modo carino per ogni gene
        for info in sorted(lengths_info, key=lambda x: x["length"], reverse=True):
            print(f"  - {info['species']:<30} | {info['id']:<18} | Lunghezza: {info['length']:>5} bp")
            
        print("") # Spazio tra geni

def main():
    report_fasta_lengths()

if __name__ == "__main__":
    main()
