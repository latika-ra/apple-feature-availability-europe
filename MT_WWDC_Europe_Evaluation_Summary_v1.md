# MT WWDC Europe Evaluation Summary v1

This document summarizes the MT assessment files currently available in this repository for the WWDC Europe evaluation set.

## Included source files

| File | Locale | Deliverable | Project | Assessor | Assessment date | Raw MT correctness |
| --- | --- | --- | --- | --- | --- | --- |
| [MT_Assessment_Form_iOS_Overview_FI_2a62.pdf](mt_assessments/source_files/MT_Assessment_Form_iOS_Overview_FI_2a62.pdf) | fi-FI | INT Overview | iOS Overview | Tatu Henttonen | 2026-06-23 | 70% |

## Roll-up

| Locale | Score | Quality band | Total logged errors | Main recurring issue |
| --- | ---: | --- | ---: | --- |
| fi-FI | 70% | Good | 138 | Meaning omissions |

Scoring band reference from the assessment tool:

- 80-100%: Excellent
- 60-79%: Good
- 40-59%: Acceptable
- 20-39%: Poor
- 0-19%: Very poor

## fi-FI - iOS Overview

### Assessment metadata

- Source file: `mt_assessments/source_files/MT_Assessment_Form_iOS_Overview_FI_2a62.pdf`
- Language pair: fi-FI
- Deliverable type: INT Overview
- Project name: iOS Overview
- Assessor: Tatu Henttonen
- Date: 2026-06-23
- Automated score: 70%
- Assessor score: 70%
- Quality band: Good

### Assessor feedback

The most frequent issue was incomplete segments. Other recurring issues included incorrect model numbers, unnatural style, and mistranslations.

### Error distribution

| Error type | Count | Share of logged errors |
| --- | ---: | ---: |
| Meaning - Omission | 86 | 62.3% |
| Style - Unnatural | 12 | 8.7% |
| Meaning - Mistranslation | 10 | 7.2% |
| Language - Grammar/syntax | 6 | 4.3% |
| Tech - Numeric value | 5 | 3.6% |
| Meaning - Inaccuracy | 5 | 3.6% |
| Marcom - Style | 5 | 3.6% |
| Tech - Invented word | 3 | 2.2% |
| Language - Capitalisation | 2 | 1.4% |
| Marcom - DNT | 2 | 1.4% |
| Tech - Segment not translated | 1 | 0.7% |
| Language - Punctuation | 1 | 0.7% |
| Tech - Word not translated | 0 | 0.0% |
| Tech - Missing TM match | 0 | 0.0% |
| Tech - HTML code | 0 | 0.0% |
| Tech - WorldServer tag | 0 | 0.0% |
| Meaning - Addition | 0 | 0.0% |
| Language - Conjugation | 0 | 0.0% |
| Language - Incorrect character | 0 | 0.0% |
| Language - Text orientation | 0 | 0.0% |
| Language - Spelling | 0 | 0.0% |
| Style - Inappropriate | 0 | 0.0% |
| Style - Heavy | 0 | 0.0% |
| Style - Consistency | 0 | 0.0% |
| Marcom - Tone of voice | 0 | 0.0% |
| Marcom - Terminology | 0 | 0.0% |
| Marcom - Special character | 0 | 0.0% |

### Key observations

- Meaning omissions account for nearly two thirds of all logged errors and are the main driver of the 70% score.
- Numeric-value errors indicate version/model-number handling should be checked carefully for this content type.
- Several DNT notes were related to alt-text describing English copy in images, which may need clearer classification guidance for future assessments.
- Style and Marcom issues are present but secondary to content completeness and meaning accuracy.
