# Reproduce the external component results offline
Use Python 3.10+ and PyArrow to read the two published SNLI parquet files. Download the exact version linked in the frozen protocol from:
- https://huggingface.co/datasets/stanfordnlp/snli/resolve/cdb5c3d5eed6ead6e5a341c8e56e669bb666725b/plain_text/validation-00000-of-00001.parquet (save as validation.parquet)
- https://huggingface.co/datasets/stanfordnlp/snli/resolve/cdb5c3d5eed6ead6e5a341c8e56e669bb666725b/plain_text/test-00000-of-00001.parquet (save as test.parquet)

Do not alter the protocol file; compare its SHA-256 and each file SHA-256 with snli_results.json. The original corpus licence is CC BY-SA 4.0; credit the Stanford NLP Group and Bowman et al. 2015. Run python run_snli_baseline.py. No text or model weights are generated.

For the AIS annotation aggregation, download ann_qrecc.csv and ann_wow.csv from https://github.com/google-research-datasets/AIS/tree/d3c826d0ab3323fb6f0e17e4414abde98f91bb06 (CC BY 4.0, credit Google Research and Rashkin et al. 2021); compare file SHA-256 from ais_results.json and run python ais_aggregate.py. Do not publish raw outputs.

The UK panel manifest and ledger were frozen prior to native captures. Run python -m unittest test_panel_report.py and python panel_report.py. The public template reports 0/270 captured and null rates. Actual filled ledgers belong in restricted local research storage only after permissions are established; never commit raw evidence or private customer data. The validator checks declared metadata, not actual human independence or permission authenticity. It cannot certify provenance by itself.
