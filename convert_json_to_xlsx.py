import json
import pandas as pd

with open('/home/annemi/mirna-analysis/analisi_geni_output.json', 'r') as f:
    data = json.load(f)

rows = []
for item in data:
    gene = item.get('gene', {})
    transcripts = item.get('transcripts', [])
    
    if not transcripts:
        rows.append({
            'gene_id': gene.get('id'),
            'gene_symbol': gene.get('symbol'),
            'gene_species': gene.get('species'),
            'gene_biotype': gene.get('biotype'),
            'transcript_id': None,
            'transcript_name': None,
            'transcript_biotype': None,
            'is_canonical': None,
            'cdna_length': None
        })
    else:
        for t in transcripts:
            rows.append({
                'gene_id': gene.get('id'),
                'gene_symbol': gene.get('symbol'),
                'gene_species': gene.get('species'),
                'gene_biotype': gene.get('biotype'),
                'transcript_id': t.get('id'),
                'transcript_name': t.get('name'),
                'transcript_biotype': t.get('biotype'),
                'is_canonical': t.get('is_canonical'),
                'cdna_length': t.get('cdna_length')
            })

df = pd.DataFrame(rows)
df.to_excel('/home/annemi/mirna-analysis/analisi_geni_output.xlsx', index=False)
print("Conversion complete: analisi_geni_output.xlsx")
