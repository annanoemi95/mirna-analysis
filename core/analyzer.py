from typing import List, Dict, Any

class TranscriptAnalyzer:
    """
    Classe adibita al parsing e all'estrazione di metriche
    significative dai complessi JSON restituiti da Ensembl sulle entità genetiche.
    """
    
    @staticmethod
    def extract_transcripts(lookup_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Estrae la lista dei trascritti dai dati di lookup passati."""
        return lookup_data.get("Transcript", [])

    @staticmethod
    def calculate_cdna_length(transcript: Dict[str, Any], cdna_sequence: str = None) -> int:
        """
        Calcola la lunghezza del cDNA per un dato trascritto.
        Da usare in fase di ispezione API se la stringa diretta `cdna_sequence` è fornita,
        altrimenti itera gli esoni.
        """
        if cdna_sequence:
            return len(cdna_sequence)
            
        exons = transcript.get("Exon", [])
        length = 0
        for exon in exons:
            start = exon.get("start", 0)
            end = exon.get("end", -1)
            length += (end - start + 1)
            
        return length

    def build_json_ready_structure(self, lookup_data: Dict[str, Any], 
                                   transcript_sequences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Produce una struttura dati finale ad albero standardizzata,
        pronta per l'esportazione verso JSON o Pandas dataframe.
        """
        if transcript_sequences is None:
            transcript_sequences = {}
            
        transcripts = self.extract_transcripts(lookup_data)
        processed_transcripts = []
        
        for t in transcripts:
            if t.get("biotype") != "protein_coding":
                continue
                
            t_id = t.get("id")
            
            seq_data = transcript_sequences.get(t_id)
            seq_string = seq_data.get("seq") if isinstance(seq_data, dict) else seq_data
            
            cdna_len = self.calculate_cdna_length(t, cdna_sequence=seq_string)
            
            t_info = {
                "id": t_id,
                "name": t.get("display_name"),
                "biotype": t.get("biotype"),
                "is_canonical": bool(t.get("is_canonical")),
                "cdna_length": cdna_len
            }
            processed_transcripts.append(t_info)
            
        return {
            "gene": {
                "id": lookup_data.get("id"),
                "symbol": lookup_data.get("display_name"),
                "species": lookup_data.get("species"),
                "biotype": lookup_data.get("biotype")
            },
            "transcripts": processed_transcripts
        }
