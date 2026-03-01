import os
import sys
from pathlib import Path

try:
    from Bio import SeqIO
except ImportError:
    print("[ERRORE] La libreria Biopython non è installata nel tuo ambiente.")
    print("Per favore installala con: pip install biopython")
    sys.exit(1)

def search_sequence_in_fastas(query_sequence, target_gene=None, base_dir="fasta_output"):
    """
    Cerca una sequenza nucleotidica all'interno dei file FASTA.
    Se si specifica target_gene, cerca solo nella rispettiva sottocartella.
    """
    query_sequence = query_sequence.strip().upper()
    
    # Se viene specificato un gene, la directory in cui cercare diventa fasta_output/NomeGene
    search_dir = os.path.join(base_dir, target_gene) if target_gene else base_dir
    
    if not os.path.exists(search_dir):
        print(f"[ERRORE] La cartella '{search_dir}' non esiste.")
        if target_gene:
             print(f"Probabilmente il gene '{target_gene}' non è stato scaricato oppure è scritto in modo errato.")
        else:
             print("Assicurati di aver prima scaricato i file con download_fastas.py.")
        return

    # Trova tutti i file .fasta inclusi quelli nelle sottocartelle
    fasta_files = list(Path(search_dir).rglob("*.fasta"))
    
    if not fasta_files:
        print(f"[AVVISO] Nessun file FASTA trovato all'interno di '{base_dir}'.")
        return
        
    print(f"Ricerca della sequenza '{query_sequence}' in {len(fasta_files)} file FASTA...\n")
    
    found_count = 0
    
    for fasta_file in fasta_files:
        try:
            # SeqIO gestisce tranquillamente eventuali a capi multipli nei FASTA
            for record in SeqIO.parse(fasta_file, "fasta"):
                record_seq_upper = str(record.seq).upper()
                
                # Controllo di presenza
                if query_sequence in record_seq_upper:
                    # Estraiamo informazioni per un output leggibile dal nome del file
                    filename = fasta_file.stem  # Nome senza estensione
                    
                    if "human_canonical" in filename:
                        species = "Homo_sapiens"
                        gene = filename.split("_")[0]
                    else:
                        parts = filename.split("_")
                        gene = parts[0]
                        # Ricostruiamo il nome della specie sapendo il pattern generato
                        species = "_".join(parts[1:-1])

                    print(f"✅ TROVATA!  Gene: {gene:<10} | Specie: {species:<30} | File: {fasta_file.name}")
                    found_count += 1
                    
                    # Una volta trovata in un FASTA, non serve cercare oltre in questo specifico file
                    break
                    
        except Exception as e:
            print(f"[!] Errore nella lettura del file {fasta_file.name}: {e}")

    print(f"\n--- Riepilogo ---")
    print(f"La sequenza è presente in {found_count} file su {len(fasta_files)} totali analizzati.")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Cerca una sequenza nucleotidica all'interno dei file FASTA scaricati.")
    parser.add_argument("sequence", nargs="?", help="La sequenza nucleotidica da cercare (es. ATGGAGC)")
    parser.add_argument("-g", "--gene", help="Opzionale. Restringe la ricerca a uno specifico gene (es. ERBB2)", default=None)
    
    args = parser.parse_args()
    
    query = args.sequence
    target_gene = args.gene

    # Se non è passata la sequenza da terminale, apriamo la modalità interattiva
    if not query:
        print("--- Ricerca Sequenza FASTA ---")
        query = input("Inserisci la sequenza nucleotidica (es. ATGGAGC) da cercare: ")
        if not query.strip():
             print("Non hai inserito alcuna sequenza. Uscita.")
             sys.exit(0)
             
        # In modalità interattiva chiediamo anche per il gene
        gene_input = input("Vuoi cercare solo in un gene specifico? (Scrivi il nome del gene, o premi INVIO per cercarli tutti): ")
        if gene_input.strip():
            target_gene = gene_input.strip()
            
    search_sequence_in_fastas(query, target_gene)

if __name__ == "__main__":
    main()
