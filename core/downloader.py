import os
import time
from typing import List
import config
from .api import EnsemblClient
from .analyzer import TranscriptAnalyzer


class FastaDownloader:
    """
    Gestisce il processo massivo selettivo del download dei file testuali FASTA.
    Integra regole stringenti sulla discordanza delle lunghezze nucleotidiche.
    """
    
    def __init__(self, output_dir: str = config.FASTA_DIR):
        self.output_dir = output_dir
        self.client = EnsemblClient()
        self.analyzer = TranscriptAnalyzer()
        os.makedirs(self.output_dir, exist_ok=True)

    def download_genes(self, genes: List[str], species_list: List[str], enforce_length_filter: bool = True):
        """Metodo principale per scaricare una lista intera di geni lungo varie specie."""
        print(f"\n--- Inizio download file FASTA in '{self.output_dir}' ---")
        
        for gene in genes:
            print(f"\n[FASTA] Elaborazione gene: {gene}")
            human_canonical_len = None
            
            # Crea sottocartella gene
            gene_fasta_dir = os.path.join(self.output_dir, gene)
            os.makedirs(gene_fasta_dir, exist_ok=True)
            
            # 1. Recupera riferimento speculare umano
            human_species = next((s for s in species_list if s.lower() in ("human", "homo_sapiens")), "Homo_sapiens")
            try:
                human_lookup = self.client.get_gene_lookup(human_species, gene)
                human_transcripts = self.analyzer.extract_transcripts(human_lookup)
                
                for t in human_transcripts:
                    if t.get("biotype") == "protein_coding" and t.get("is_canonical") == 1:
                        t_id = t.get("id")
                        human_canonical_len = self.analyzer.calculate_cdna_length(t)
                        
                        try:
                            fasta_text = self.client.get_cdna_sequence_fasta(t_id)
                            filename = os.path.join(gene_fasta_dir, f"{gene}_human_canonical_{t_id}.fasta")
                            with open(filename, "w", encoding="utf-8") as f:
                                f.write(fasta_text)
                            print(f"  -> Salvato canonico umano: {filename} (Len: {human_canonical_len})")
                        except Exception as e:
                            print(f"  [!] Errore download FASTA umano {t_id}: {e}")
                            
                        break # Uscita avendo trovato il canonico
            except Exception as e:
                print(f"  [!] Errore nel recupero lookup human per {gene}: {e}")
                continue

            if human_canonical_len is None:
                print(f"  [!] Trascritto canonico umano non trovato o non calcolabile per {gene}. Salto le altre specie.")
                continue
                
            # 2. Per le altre specie, proxy il filtraggio
            for species in species_list:
                if species.lower() in ("human", "homo_sapiens"):
                    continue
                    
                print(f"  [FASTA] Verifica specie: {species}")
                try:
                    lookup_data = self.client.get_gene_lookup(species, gene)
                    transcripts = self.analyzer.extract_transcripts(lookup_data)
                    
                    valid_transcripts = []
                    canonical_t = None
                    
                    for t in transcripts:
                        if t.get("biotype") != "protein_coding" or not t.get("id"):
                            continue
                        t["_cdna_length"] = self.analyzer.calculate_cdna_length(t)
                        valid_transcripts.append(t)
                        if t.get("is_canonical") == 1:
                            canonical_t = t
                    
                    if not valid_transcripts:
                        print(f"    [!] Nessun trascritto protein_coding valido per {species}.")
                        continue
                        
                    best_t = None
                    
                    if not enforce_length_filter:
                        # Modalità senza filtri di lunghezza: scarica sempre e solo il canonico
                        if canonical_t is not None:
                            best_t = canonical_t
                        else:
                            print(f"    [!] Nessun trascritto canonico trovato per {species}. Salto in modalità solo-canonico.")
                            continue
                            
                        t_id = best_t["id"]
                        t_len = best_t["_cdna_length"]
                        diff = abs(t_len - human_canonical_len)
                    else:
                        # Canonico nel range tolleranza
                        if canonical_t is not None:
                            diff_canonical = abs(canonical_t["_cdna_length"] - human_canonical_len)
                            if diff_canonical <= config.CANONICAL_TOLERANCE_BP:
                                best_t = canonical_t
                        
                        # Altrimenti il più simile
                        if best_t is None:
                            best_t = min(valid_transcripts, key=lambda tx: abs(tx["_cdna_length"] - human_canonical_len))
                            
                        t_id = best_t["id"]
                        t_len = best_t["_cdna_length"]
                        diff = abs(t_len - human_canonical_len)
                        
                        # Rigetto per soglia max discrepanza
                        if diff > config.MAX_LENGTH_DIFF_BP:
                            print(f"    [!] Trascritto {species} scartato: differisce dal canonico umano (Diff {diff} > {config.MAX_LENGTH_DIFF_BP}).")
                            continue
                        
                    try:
                        fasta_text = self.client.get_cdna_sequence_fasta(t_id)
                        filename = os.path.join(gene_fasta_dir, f"{gene}_{species}_{t_id}.fasta")
                        with open(filename, "w", encoding="utf-8") as f:
                            f.write(fasta_text)
                            
                        if best_t == canonical_t:
                            print(f"    -> Salvato canonico: {filename} (Diff {diff} | Len {t_len})")
                        else:
                            print(f"    -> Salvato alternativo (simile): {filename} (Diff {diff} | Len {t_len})")
                    except Exception as e:
                        print(f"    [!] Errore download FASTA {species}: {e}")
                except Exception as e:
                    print(f"  [!] Errore lookup specie {species} per {gene}: {e}")

        print("\n[FASTA] Processo completato!")
