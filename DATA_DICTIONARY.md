# Data dictionary

All files are comma-separated text (UTF-8) with one header row. An empty cell means that the value does not exist, for example an age on a record in which nothing could be verified.

## table3_longest_useful_burst.csv

Table 3. 20 rows, computed.

| Column | Meaning |
|---|---|
| `loss` | packet loss rate, p |
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `longest_mean_burst_where_redundancy_helps` | longest tested mean burst at which some layout with n > k has a lower mean age than n = k (g = 1, n up to 3k) |

## table4_table6_main_example.csv

Tables 4 and 6 (all but TESLA). 35 rows, computed.

| Column | Meaning |
|---|---|
| `scheme` | way of protecting the signature and the data |
| `design_goal` | quantity that the layout minimises |
| `loss` | packet loss rate, p |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `packets_sent` | n: packets sent per group |
| `packets_to_verify` | m: packets needed to verify the signature |
| `groups` | g: signed groups per round |
| `mean_age` | exact mean Age of Information (packet slots) |
| `median_age` | age not exceeded during 50% of the time (slots) |
| `a95` | age not exceeded during 95% of the time (slots) |
| `a99` | age not exceeded during 99% of the time (slots) |
| `delivery` | share of readings that are verified |

## tesla_reference.csv

Table 4, TESLA row. 40 rows, simulated.

| Column | Meaning |
|---|---|
| `loss` | packet loss rate, p |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `seed` | seed of the random generator |
| `simulated_age` | simulated mean age (slots) |
| `simulated_delivery` | simulated share of readings delivered |

## table5_scheme_comparison.csv

Table 5 and the hybrid cases in Section VIII-C. 324 rows, computed.

| Column | Meaning |
|---|---|
| `system` | readings per round x bytes per reading (500x24, 100x64 or 500x128) |
| `signature` | signature scheme |
| `packet_bytes` | payload per packet, L (bytes) |
| `loss` | packet loss rate, p |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `scheme` | way of protecting the signature and the data |
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `packets_sent` | n: packets sent per group |
| `packets_to_verify` | m: packets needed to verify the signature |
| `groups` | g: signed groups per round |
| `mean_age` | exact mean Age of Information (packet slots) |
| `delivery` | share of readings that are verified |

## table7_interleaving.csv

Table 7. 36 rows, simulated.

| Column | Meaning |
|---|---|
| `system_and_signature` | system and signature scheme |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `interleaving_depth` | number of groups interleaved (1 = none) |
| `mean_age` | exact mean Age of Information (packet slots) |
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `packets_sent` | n: packets sent per group |
| `groups` | g: signed groups per round |

## table8_processing_times.csv

Table 8. 12 rows, measured on a cloud virtual machine, not on embedded hardware.

| Column | Meaning |
|---|---|
| `item` | signature scheme on a 6000-byte message, or a full group with ML-DSA-44 |
| `operation` | operation timed |
| `median_microseconds` | median of 3000 runs (microseconds) |
| `percentile95_microseconds` | 95th percentile of 3000 runs (microseconds) |

## figure3_validation.csv

Fig. 3. 358 rows, computed and simulated.

| Column | Meaning |
|---|---|
| `panel` | panel of the figure |
| `kind` | curve = exact formula, simulated mean = mean of 12 simulation runs, cell = one cell of the map |
| `series` | name in the legend |
| `x` | value on the horizontal axis |
| `y` | value on the vertical axis (for cells: loss in percent) |
| `value` | for cells: number of extra packets with the lowest age |

## figure4_redundancy.csv

Fig. 4. 370 rows, computed.

| Column | Meaning |
|---|---|
| `panel` | panel of the figure |
| `kind` | curve = exact formula, simulated mean = mean of 12 simulation runs, cell = one cell of the map |
| `series` | name in the legend |
| `x` | value on the horizontal axis |
| `y` | value on the vertical axis (for cells: loss in percent) |
| `value` | for cells: number of extra packets with the lowest age |

## figure5_packet_size_sweep.csv

Fig. 5. 1200 rows, computed.

| Column | Meaning |
|---|---|
| `system` | readings per round x bytes per reading (500x24, 100x64 or 500x128) |
| `signature` | signature scheme |
| `packet_bytes` | payload per packet, L (bytes) |
| `loss` | packet loss rate, p |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `scheme` | way of protecting the signature and the data |
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `packets_sent` | n: packets sent per group |
| `packets_to_verify` | m: packets needed to verify the signature |
| `groups` | g: signed groups per round |
| `mean_age` | exact mean Age of Information (packet slots) |
| `delivery` | share of readings that are verified |

## figure6_percentiles.csv

Fig. 6. 568 rows, computed.

| Column | Meaning |
|---|---|
| `panel` | panel of the figure |
| `kind` | curve = exact formula, simulated mean = mean of 12 simulation runs, cell = one cell of the map |
| `series` | name in the legend |
| `x` | value on the horizontal axis |
| `y` | value on the vertical axis (for cells: loss in percent) |
| `value` | for cells: number of extra packets with the lowest age |

## flocklab_links.csv

the 176 recorded links. 176 rows, from FlockLab records.

| Column | Meaning |
|---|---|
| `sender` | FlockLab node that sent |
| `receiver` | FlockLab node that received |
| `share_of_fully_lost_tests` | share of 100-packet tests in which nothing was received |
| `loss_fitted_odd_tests` | loss rate on the odd tests |
| `mean_burst_fitted_odd_tests` | mean burst on the odd tests (packets) |
| `loss_fitted_first_half` | loss rate on the first half |
| `mean_burst_fitted_first_half` | mean burst on the first half (packets) |

## flocklab_designed_layouts.csv

Table 9 and Fig. 7b. 3520 rows, from FlockLab records.

| Column | Meaning |
|---|---|
| `sender` | FlockLab node that sent |
| `receiver` | FlockLab node that received |
| `split` | odd/even = fitted on odd tests, measured on even tests; time = fitted on the first half of the tests, measured on the second |
| `signature` | signature scheme |
| `packet_bytes` | payload per packet, L (bytes) |
| `scheme` | way of protecting the signature and the data |
| `measured_mean_age` | mean age when the scheme is replayed on the recorded losses (slots) |
| `predicted_mean_age` | mean age predicted by the two-state model (slots) |

## flocklab_fixed_layouts.csv

Table 9 (redundancy), Table 10 and Fig. 7a. 2112 rows, from FlockLab records.

| Column | Meaning |
|---|---|
| `sender` | FlockLab node that sent |
| `receiver` | FlockLab node that received |
| `split` | odd/even = fitted on odd tests, measured on even tests; time = fitted on the first half of the tests, measured on the second |
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `packets_sent` | n: packets sent per group |
| `packets_to_verify` | m: packets needed to verify the signature |
| `groups` | g: signed groups per round |
| `measured_mean_age` | mean age when the scheme is replayed on the recorded losses (slots) |
| `two_state_mean_age` | mean age predicted by the two-state model (slots) |
| `independent_loss_mean_age` | mean age predicted with independent losses (slots) |
| `four_state_mean_age` | mean age predicted by the four-state model (slots) |
| `measured_a99` | age not exceeded during 99% of the time on the recorded losses (slots) |
| `two_state_a99` | the same, predicted by the two-state model (slots) |
| `four_state_a99` | the same, predicted by the four-state model (slots) |

## flocklab_percentile_designs.csv

Section VIII-H. 1408 rows, from FlockLab records.

| Column | Meaning |
|---|---|
| `sender` | FlockLab node that sent |
| `receiver` | FlockLab node that received |
| `split` | odd/even = fitted on odd tests, measured on even tests; time = fitted on the first half of the tests, measured on the second |
| `scheme` | way of protecting the signature and the data |
| `design_goal` | quantity that the layout minimises |
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `packets_sent` | n: packets sent per group |
| `packets_to_verify` | m: packets needed to verify the signature |
| `groups` | g: signed groups per round |
| `measured_mean_age` | mean age when the scheme is replayed on the recorded losses (slots) |
| `measured_a99` | age not exceeded during 99% of the time on the recorded losses (slots) |

## multicast_groups.csv

Fig. 7c and Section VIII-I. 300 rows, from FlockLab records.

| Column | Meaning |
|---|---|
| `sender` | FlockLab node that sent |
| `receivers` | number of receivers in the group |
| `common_tests` | tests recorded by all receivers of the group |
| `loss_correlation_between_receivers` | median pairwise correlation of the losses |
| `signature` | signature scheme |
| `packet_bytes` | payload per packet, L (bytes) |
| `design_goal` | quantity that the layout minimises |
| `scheme` | way of protecting the signature and the data |
| `measured_age` | age on the recorded losses, for the design goal of the row (slots) |
| `predicted_age` | age predicted by the two-state model (slots) |
| `measured_age_with_own_layout_per_receiver` | age if every receiver could have its own best layout (slots) |

## orbit_links.csv

ORBIT results in Sections VIII-G and VIII-J. 202 rows, from ORBIT records.

| Column | Meaning |
|---|---|
| `record` | path of the trace file in the source folder |
| `packets` | packets in the record |
| `loss` | packet loss rate, p |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `measured_age_13_13_13_1` | mean age on the record with layout (13, 13, 13, 1) (slots) |
| `two_state_age_13_13_13_1` | mean age from the two-state model with layout (13, 13, 13, 1) (slots) |
| `measured_age_13_20_13_1` | mean age on the record with layout (13, 20, 13, 1) (slots) |
| `two_state_age_13_20_13_1` | mean age from the two-state model with layout (13, 20, 13, 1) (slots) |
| `measured_age_9_15_9_2` | mean age on the record with layout (9, 15, 9, 2) (slots) |
| `two_state_age_9_15_9_2` | mean age from the two-state model with layout (9, 15, 9, 2) (slots) |
| `measured_age_11_11_6_2` | mean age on the record with layout (11, 11, 6, 2) (slots) |
| `two_state_age_11_11_6_2` | mean age from the two-state model with layout (11, 11, 6, 2) (slots) |
| `measured_age_7_7_6_3` | mean age on the record with layout (7, 7, 6, 3) (slots) |
| `two_state_age_7_7_6_3` | mean age from the two-state model with layout (7, 7, 6, 3) (slots) |
| `measured_age_5_5_5_5` | mean age on the record with layout (5, 5, 5, 5) (slots) |
| `two_state_age_5_5_5_5` | mean age from the two-state model with layout (5, 5, 5, 5) (slots) |

## prototype_runs.csv

prototype ages in Section VIII-A. 40 rows, real signatures and erasure code, generated losses.

| Column | Meaning |
|---|---|
| `scheme` | way of protecting the signature and the data |
| `run` | run number |
| `measured_age_slots` | mean age measured with the prototype (slots) |
| `groups_sent` | signed groups sent |
| `wrong_releases` | releases of wrong data |

## prototype_tampering.csv

altered packets in Section VIII-A. 3 rows, real signatures and erasure code.

| Column | Meaning |
|---|---|
| `test` | what was done |
| `expected_result` | correct reaction |
| `times_observed` | times the correct reaction was seen |
| `trials` | number of trials |

## grouping_rule.csv

square-root rule in Section VIII-E. 54 rows, computed.

| Column | Meaning |
|---|---|
| `system` | readings per round x bytes per reading (500x24, 100x64 or 500x128) |
| `signature` | signature scheme |
| `loss` | packet loss rate, p |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `groups_by_rule` | groups by the square-root rule |
| `age_with_rule` | mean age with that number of groups (slots) |
| `best_groups` | groups in the best layout |
| `best_age` | lowest mean age (slots) |
| `excess_percent` | excess of the rule over the best (percent) |

## wrong_channel_estimates.csv

wrong estimates in Section VIII-E. 135 rows, computed.

| Column | Meaning |
|---|---|
| `signature_bytes` | length of one signature (bytes) |
| `packet_bytes` | payload per packet, L (bytes) |
| `true_loss` | loss rate of the channel |
| `true_mean_burst` | mean burst of the channel (packets) |
| `loss_factor` | assumed loss divided by true loss |
| `burst_factor` | assumed mean burst divided by true mean burst |
| `excess_age_percent` | excess age caused by the wrong estimate (percent) |

## validation_simulation.csv

80 random settings in Section VIII-A. 80 rows, computed and simulated.

| Column | Meaning |
|---|---|
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `packets_sent` | n: packets sent per group |
| `packets_to_verify` | m: packets needed to verify the signature |
| `groups` | g: signed groups per round |
| `loss` | packet loss rate, p |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `exact_age` | mean age from Theorem 1 (slots) |
| `simulated_age` | simulated mean age (slots) |
| `simulated_age_standard_error` | standard error of the simulated age over 20 runs (slots) |
| `difference_percent` | formula minus reference, in percent of the reference |
| `exact_delivery` | delivery from the formula |
| `simulated_delivery` | simulated share of readings delivered |

## validation_independent_blocks.csv

1332 settings for Theorem 2. 1332 rows, computed.

| Column | Meaning |
|---|---|
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `packets_sent` | n: packets sent per group |
| `groups` | g: signed groups per round |
| `loss` | packet loss rate, p |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `exact_age` | mean age from Theorem 1 (slots) |
| `independent_block_age` | mean age if blocks were independent (slots) |

## validation_long_burst.csv

300 layouts for Theorem 3. 300 rows, computed.

| Column | Meaning |
|---|---|
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `packets_sent` | n: packets sent per group |
| `packets_to_verify` | m: packets needed to verify the signature |
| `groups` | g: signed groups per round |
| `loss` | packet loss rate, p |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `exact_age_minus_loss_times_burst` | mean age minus p times B (slots) |
| `limit_theorem_3` | constant part of the long-burst limit (slots) |
| `difference_percent` | formula minus reference, in percent of the reference |

## validation_distribution.csv

400 layouts for Proposition 1. 400 rows, computed.

| Column | Meaning |
|---|---|
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `packets_sent` | n: packets sent per group |
| `packets_to_verify` | m: packets needed to verify the signature |
| `groups` | g: signed groups per round |
| `loss` | packet loss rate, p |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `mean_from_theorem_1` | mean age from Theorem 1 (slots) |
| `mean_from_proposition_1` | mean of the distribution in Proposition 1 (slots) |
| `relative_difference` | relative difference of the two |

## validation_a99.csv

six layouts for the 99% age. 6 rows, computed and simulated.

| Column | Meaning |
|---|---|
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `packets_sent` | n: packets sent per group |
| `packets_to_verify` | m: packets needed to verify the signature |
| `groups` | g: signed groups per round |
| `loss` | packet loss rate, p |
| `mean_burst` | mean length of a loss burst, B (packets) |
| `exact_a99` | 99% age from Proposition 1 (slots) |
| `simulated_a99` | 99% age in simulation (slots) |
| `difference_percent` | formula minus reference, in percent of the reference |

## validation_single_switch.csv

72 combinations after Corollary 1. 72 rows, computed.

| Column | Meaning |
|---|---|
| `loss` | packet loss rate, p |
| `groups` | g: signed groups per round |
| `data_packets` | k: packets that carry data (for SAIDA all packets of a group) |
| `changes_of_answer` | how often the answer to 'does redundancy help?' changes as the burst grows from 1 to 200 packets |
| `redundancy_helps_at_shortest_burst` | 1 = yes, 0 = no |
| `redundancy_helps_at_burst_200` | 1 = yes, 0 = no |
