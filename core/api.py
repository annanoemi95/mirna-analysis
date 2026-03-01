import requests
import time
from typing import Dict, Any, Optional
import config

class EnsemblClient:
    """
    Client OOP per interfacciarsi con la Ensembl REST API.
    Gestisce le richieste crittate, i timeout e il rate limiting.
    """
    def __init__(self, base_url: str = config.ENSEMBL_BASE_URL, pause_seconds: float = config.API_PAUSE_SECONDS):
        self.base_url = base_url.rstrip("/")
        self.pause_seconds = pause_seconds
        
    def _make_request(self, endpoint: str, params: Optional[Dict[str, Any]] = None, 
                      headers: Optional[Dict[str, str]] = None, return_json: bool = True):
        """Metodo interno universale per le richieste HTTP."""
        url = f"{self.base_url}{endpoint}"
        if headers is None:
            headers = {"Content-Type": "application/json"}
            
        try:
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            # Rate limiting base
            if self.pause_seconds > 0:
                time.sleep(self.pause_seconds)
                
            if return_json:
                return response.json()
            return response.text
            
        except requests.exceptions.HTTPError as e:
            # Rilancia l'errore per essere gestito dal chiamante, ma arricchisce il messaggio
            raise RuntimeError(f"HTTPError on API call {url}: {e.response.text}") from e
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Network error on API call {url}: {e}") from e

    def get_gene_lookup(self, species: str, gene_symbol: str) -> Dict[str, Any]:
        """Recupera le info estese (trascritti inclusi) di un gene omettendo l'ID."""
        endpoint = f"/lookup/symbol/{species}/{gene_symbol}"
        params = {"expand": "1"}
        return self._make_request(endpoint, params=params)

    def get_gene_lookup_by_id(self, gene_id: str) -> Dict[str, Any]:
        """Recupera le info a partire dall'Ensembl ID."""
        endpoint = f"/lookup/id/{gene_id}"
        return self._make_request(endpoint)

    def get_orthologs(self, human_gene_id: str) -> Dict[str, Any]:
        """Recupera informazioni di omologia/ortologhi."""
        endpoint = f"/homology/id/{human_gene_id}"
        return self._make_request(endpoint)

    def get_cdna_sequence(self, transcript_id: str) -> Dict[str, Any]:
        """Recupera dati json cDNA per un Transcript ID."""
        endpoint = f"/sequence/id/{transcript_id}"
        params = {"type": "cdna"}
        return self._make_request(endpoint, params=params)

    def get_cdna_sequence_fasta(self, transcript_id: str) -> str:
        """Recupera la sequenza formato testo puro FASTA."""
        endpoint = f"/sequence/id/{transcript_id}"
        params = {"type": "cdna"}
        headers = {"Content-Type": "text/x-fasta"}
        return self._make_request(endpoint, params=params, headers=headers, return_json=False)
