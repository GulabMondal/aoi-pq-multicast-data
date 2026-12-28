# Data and code for "Age of Information in Post-Quantum Authenticated Multicast over Bursty Channels: Joint Signature Batching and Redundancy Allocation"

Gulab Kumar Mondal, Dharampal Singh, Biswarup Neogi, Sanjeev Kumar Ojha and Raman Saurabh

Contact: Gulab Kumar Mondal, gulabmondal121@gmail.com

- `data/`: every table, plotted curve and check of the paper as CSV files. `DATA_DICTIONARY.md` explains each column.
- `code/`: programs that produce these files. `code/data/` holds the same results in the form that the programs read.
- `SHA256SUMS.txt`: checksums.

Ages are in packet slots: one slot is the time to send one packet. A layout is written (k, n, m, g): data packets, packets sent per group, packets needed to verify, and signed groups per round.

## Which file belongs to which result

| File in `data/` | Result in the paper | Kind of data |
|---|---|---|
| `table3_longest_useful_burst.csv` | Table 3 | computed |
| `table4_table6_main_example.csv` | Tables 4 and 6 (all but TESLA) | computed |
| `tesla_reference.csv` | Table 4, TESLA row | simulated |
| `table5_scheme_comparison.csv` | Table 5 and the hybrid cases in Section VIII-C | computed |
| `table7_interleaving.csv` | Table 7 | simulated |
| `table8_processing_times.csv` | Table 8 | measured on a cloud virtual machine, not on embedded hardware |
| `figure3_validation.csv` | Fig. 3 | computed and simulated |
| `figure4_redundancy.csv` | Fig. 4 | computed |
| `figure5_packet_size_sweep.csv` | Fig. 5 | computed |
| `figure6_percentiles.csv` | Fig. 6 | computed |
| `flocklab_links.csv` | the 176 recorded links | from FlockLab records |
| `flocklab_designed_layouts.csv` | Table 9 and Fig. 7b | from FlockLab records |
| `flocklab_fixed_layouts.csv` | Table 9 (redundancy), Table 10 and Fig. 7a | from FlockLab records |
| `flocklab_percentile_designs.csv` | Section VIII-H | from FlockLab records |
| `multicast_groups.csv` | Fig. 7c and Section VIII-I | from FlockLab records |
| `orbit_links.csv` | ORBIT results in Sections VIII-G and VIII-J | from ORBIT records |
| `prototype_runs.csv` | prototype ages in Section VIII-A | real signatures and erasure code, generated losses |
| `prototype_tampering.csv` | altered packets in Section VIII-A | real signatures and erasure code |
| `grouping_rule.csv` | square-root rule in Section VIII-E | computed |
| `wrong_channel_estimates.csv` | wrong estimates in Section VIII-E | computed |
| `validation_simulation.csv` | 80 random settings in Section VIII-A | computed and simulated |
| `validation_independent_blocks.csv` | 1332 settings for Theorem 2 | computed |
| `validation_long_burst.csv` | 300 layouts for Theorem 3 | computed |
| `validation_distribution.csv` | 400 layouts for Proposition 1 | computed |
| `validation_a99.csv` | six layouts for the 99% age | computed and simulated |
| `validation_single_switch.csv` | 72 combinations after Corollary 1 | computed |

Figs. 1 and 2 are drawings and hold no data.

## Data from other groups (not included)

Please download these from their owners and cite them.

1. **FlockLab.** R. Jacob, R. Da Forno, R. Trüb, A. Biri and L. Thiele, "Wireless link quality estimation on FlockLab - and beyond", Zenodo, https://doi.org/10.5281/zenodo.3731498, licence CC BY 4.0. Needed files: `2019-07_preprocessed_all.zip`, `2019-08_preprocessed_all.zip` and `2019-09_preprocessed_all.zip`. The `flocklab_*.csv` files and `multicast_groups.csv` are our results computed from these records.
2. **ORBIT.** S. K. Kaul, I. Seskar and M. Gruteser, "CRAWDAD rutgers/noise", IEEE DataPort, https://doi.org/10.15783/C7B59W. We used the copy in `datasets/trace1_Rutgers/data` of https://github.com/gcerar/link-quality-estimation. `orbit_links.csv` holds only our results, not the records.

## Run the code

Needs Linux, gcc and Python 3.10 or later with numpy and matplotlib. The prototype also needs `cryptography` 50.0.1 or later (ML-DSA support) and `zfec`. We used Python 3.13, numpy 2.5.3, matplotlib 3.11.2, `cryptography` 50.0.1 and `zfec` 1.6.0. Run everything from the folder `code/`.

| Command | What it does |
|---|---|
| `python validation.py` | all checks against simulation, Table 3, TESLA, grouping rule |
| `python paper_tables.py` | Tables 4 to 6, Fig. 5, wrong estimates |
| `python interleaving_table.py` | Table 7 |
| `python prototype_test.py` | prototype runs and altered packets (`--timing` also measures times on your machine) |
| `python real_links.py FOLDER` | tests on the FlockLab links and groups; FOLDER holds the three zip files |
| `python group_info.py FOLDER` | size and loss correlation of the multicast groups |
| `python link_summary.py` | prints the numbers of the sections on recorded losses |
| `python orbit_links.py FOLDER` | tests on the ORBIT records |
| `python make_figures.py` | all figures, into `paper/figures/` |
| `python export_csv.py` | writes the CSV files from `code/data/` |

One design from Python: `from design_tool import best; best("saida", 12000, 2420, 1024, 500, 0.2, 3.0)` gives age, delivery, k, n, m and g.

Signature keys and message contents are random in every run. Measured times depend on the machine; the prototype ages do not.

## Limits

- Processing times come from one core of a cloud virtual machine. No embedded hardware was measured.
- FN-DSA-512 enters only through its signature size (666 bytes). It was not run.
- Recorded losses are replayed: no packets were sent over a radio for this work.

## Licence

Data: Creative Commons Attribution 4.0 (`LICENSE-DATA.txt`). Code: MIT (`LICENSE-CODE.txt`).
