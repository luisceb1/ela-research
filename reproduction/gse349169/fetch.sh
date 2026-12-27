set -eu
curl -fsSL --retry 3 'https://ftp.ncbi.nlm.nih.gov/geo/series/GSE349nnn/GSE349169/suppl/GSE349169_counts.tsv.gz' -o GSE349169_counts.tsv.gz
curl -fsSL --retry 3 'https://ftp.ncbi.nlm.nih.gov/geo/series/GSE349nnn/GSE349169/suppl/GSE349169_feature_ranges.rds' -o GSE349169_feature_ranges.rds
