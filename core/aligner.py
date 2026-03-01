import os
import sys
import subprocess
from pathlib import Path
import config

class MafftAligner:
    """
    Wrapper OOP per l'esecuzione dell'allineamento tramite MAFFT.
    Si occupa di leggere i fasta parziali e lanciare i subprocessi CLUSTAL.
    """
    
    def __init__(self, base_input_dir: str = config.FASTA_DIR):
        self.base_input_dir = base_input_dir

    def concatenate_fastas(self, input_dir: str, combined_fasta_path: str) -> int:
        """Legge tutti i .fasta di una sub-dir e li fonde unificando l'header."""
        fasta_files = list(Path(input_dir).glob("*.fasta"))
        if not fasta_files:
            return 0
            
        with open(combined_fasta_path, "w", encoding="utf-8") as outfile:
            for fasta_file in fasta_files:
                filename = fasta_file.stem
                parts = filename.split("_")
                
                if "human_canonical" in filename:
                    species_name = "Homo_sapiens"
                else:
                    species_name = "_".join(parts[1:-1])
                
                with open(fasta_file, "r", encoding="utf-8") as infile:
                    for line in infile:
                        if line.startswith(">"):
                            header_cleaned = line.strip()
                            transcript_id = header_cleaned.split()[0]
                            outfile.write(f"{transcript_id}_{species_name}\n")
                        else:
                            outfile.write(line.upper())
                    outfile.write("\n")
                    
        return len(fasta_files)

    def perform_mafft_alignment(self, input_fasta: str, output_clustal: str, accurate_mode: bool = False):
        """Richiama le system-call per avviare il tool CLI."""
        try:
            if accurate_mode:
                # L-INS-i algorithm (very accurate, suitable for <200 sequences)
                cmd = ["mafft", "--localpair", "--maxiterate", "1000", "--preservecase", "--clustalout", input_fasta]
            else:
                # Default auto algorithm
                cmd = ["mafft", "--auto", "--preservecase", "--clustalout", input_fasta]
                
            print(f"[MAFFT] {' '.join(cmd)}")
            
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, 
                                    text=True, check=True)
            
            with open(output_clustal, "w", encoding="utf-8") as f:
                f.write(result.stdout)
                
            print(f"[MAFFT] Allineamento salvato in: {output_clustal}")
        except subprocess.CalledProcessError as e:
            print(f"\n[ERRORE CRITICO] Fallito MAFFT (Exit {e.returncode})\nStderr: {e.stderr}")
        except FileNotFoundError:
            print("\n[ERRORE] Eseguibile 'mafft' non trovato.")
        except Exception as e:
            print(f"\n[ERRORE] Eccezione MAFFT inaspettata: {e}")

    def align_all(self, accurate_mode: bool = False):
        """Orchestratore principale che cicla tutti i geni presenti."""
        if not os.path.exists(self.base_input_dir):
            print(f"[ERRORE] Dir '{self.base_input_dir}' mancante. Esegui prima il download.")
            return

        gene_dirs = [d for d in os.listdir(self.base_input_dir) if os.path.isdir(os.path.join(self.base_input_dir, d))]
        
        if not gene_dirs:
            print("[AVVISO] Nessuna sottocartella gene trovata. Nulla da allineare.")
            return

        print(f"\n--- Inizio Allineamento (Trovate {len(gene_dirs)} cartelle gene) ---")
        for gene in gene_dirs:
            print(f"=== Processando Gene: {gene} ===")
            gene_dir_path = os.path.join(self.base_input_dir, gene)
            temp_fasta = f"combined_{gene}.fasta"
            output_align = f"alignment_{gene}_accurate.clustal" if accurate_mode else f"alignment_{gene}.clustal"
            
            num_sequences = self.concatenate_fastas(gene_dir_path, temp_fasta)
            if num_sequences < 2:
                print(f"  [AVVISO] Trovate insufficienti ({num_sequences}) sequenze per {gene}. Salto.")
                if os.path.exists(temp_fasta): os.remove(temp_fasta)
                continue
                
            self.perform_mafft_alignment(temp_fasta, output_align, accurate_mode=accurate_mode)
            
            # Non stampa la history con Biopython per tenere i log puliti in produzione
            if os.path.exists(temp_fasta):
                os.remove(temp_fasta)
        print("Tutti gli allineamenti sono stati processati.")
