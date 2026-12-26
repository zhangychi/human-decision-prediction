# Data attribution

Congressional Voting Records [Dataset]. (1987). UCI Machine Learning Repository. [DOI 10.24432/C5C01P](https://doi.org/10.24432/C5C01P).

[Dataset page](https://archive.ics.uci.edu/dataset/105/congressional%2Bvoting%2Brecords) · [Original archive](https://archive.ics.uci.edu/static/public/105/congressional+voting+records.zip) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The included [house-votes-84.data](house-votes-84.data) is the unchanged data file from the archive. The license above applies to that dataset. No endorsement by UCI is implied.

UCI groups votes, paired positions and announced positions into yes, no and unknown. In memory, the benchmark drops the first field, codes y as 1 and n as 0, omits ? as unknown and uses row position as a member identifier. The original classification target is never used. Derived scores and plots use this modified prediction task.

[Back to project](../README.md)
