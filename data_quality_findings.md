# HarvestIQ – Data Quality Findings

**Project:** HarvestIQ  
**Phase:** Phase 1 – Data Foundation and Market Analytics  
**Report:** Initial Data Quality Assessment  
**Dataset Period:** December 2025 – November 2026  
**Total Source Files:** 12  
**Total Source Records:** 4,468  
**Status:** Initial validation completed; business-rule confirmation pending.

---

## 1. Objective

The objective of this assessment is to inspect the raw transaction data, identify data quality issues, and document exceptions before creating the cleaned dataset.

The validation process covers:

- Transaction date validation
- Source-file month consistency
- Repeated transaction IDs
- Conflicting transaction records
- Exact duplicate records
- Quantity, unit and amount investigation

No original transaction records have been deleted or modified during this assessment.

## 2. Dataset Overview

The project contains 12 monthly CSV files covering December 2025 to November 2026.

Each source file contains transaction fields including:

- TXN_NO
- TXN_DATE
- TYPE
- PARTY_CODE
- PARTY_NAME
- MOBILE
- VILLAGE
- VARIETY
- GRADE
- QTY
- UNIT
- RATE
- AMOUNT
- MARKET
- PAY_DATE
- REMARKS
- OIL_PCT
- MOISTURE

A SOURCE_FILE field is added during investigation to identify the origin of each record.

## 3. Data Quality Summary

| Validation Check | Records / Groups | Status |
|---|---:|---|
| Total source records | 4,468 | Information |
| Invalid dates | 0 | Passed |
| Date mismatches | 0 | Passed |
| Conflicting transaction IDs | 7 | Review |
| Conflicting transaction rows | 14 | Review |
| Exact duplicate groups | 43 | Review |
| Rows in duplicate groups | 86 | Review |
| Extra duplicate occurrences | 43 | Review |

## 4. Date Validation Findings

The dataset contains multiple date formats, including:

- DD/MM/YY
- DD-MM-YYYY
- DD-MMM-YY
- YYYY-MM-DD

A date parsing approach was implemented to handle mixed formats and ISO-formatted dates correctly.

**Results:**
- Invalid dates: 0
- Date mismatches against source-file month: 0

**Conclusion:** All 4,468 transaction dates passed the implemented date validation checks.

## 5. Duplicate Transaction Findings

The investigation identified:

- 43 exact duplicate groups.
- 86 records belonging to those groups.
- 43 extra duplicate occurrences.

The identified duplicate groups contain identical transaction data.

**Pending decision:** Confirm with the client whether these records represent accidental duplicate entries or legitimate repeated records.

No records have been deleted.

## 6. Conflicting Transaction Findings

Seven transaction IDs were identified with differing transaction records.

| Transaction ID | Transaction Type | Quantity Values | Unit |
|---|---|---|---|
| BR10060 | Kharid | 1, 60 | Qtl |
| BR12808 | Kharid | 30, 1 | Qtl |
| BR14002 | PUR | 1, 45 | Qtl |
| BR14199 | Purchase | 1, 20 | Qtl |
| BR14239 | PUR | 1, 120 | Bori |
| BR14277 | Sale | 1, 225 | Qtl |
| BR14375 | PUR | 1, 5 | Qtl |

In these cases, the transaction ID appears twice, with differing quantity values but matching rate and amount within each pair.

**Pending decision:** The correct quantity cannot be determined from the available records alone. Client confirmation or supporting transaction documentation is required.

No conflicting records have been changed or removed.

## 7. Quantity and Rate Investigation

The dataset contains three quantity units:

- Qtl: 2,849 records
- Bori: 1,218 records
- Kg: 401 records

An exploratory AMOUNT-to-(QTY × RATE) ratio analysis was performed.

The median ratios observed were approximately:

| Unit | Median Ratio |
|---|---:|
| Bori | 0.5001 |
| Kg | 0.0100 |
| Qtl | 1.0002 |

These ratios suggest possible differences in quantity conversion or rate representation.

However, the exact business rules have not yet been confirmed.

**Pending decisions:**

1. What is the standard weight of one Bori?
2. Should all quantities be converted into quintals?
3. Is RATE recorded per kilogram or per quintal?
4. Are there different rate conventions across transaction records?
5. What is the correct formula for validating AMOUNT?

No quantity conversions or financial corrections have been applied.

## 8. Other Data Observations

The initial dataset inspection identified missing values in several fields:

| Column | Missing Records |
|---|---:|
| PARTY_CODE | 153 |
| MOBILE | 1,091 |
| VILLAGE | 479 |
| MARKET | 1,048 |
| PAY_DATE | 350 |
| REMARKS | 1,887 |
| OIL_PCT | 1,071 |
| MOISTURE | 1,140 |

Missing values have been documented but are not automatically classified as errors. Their significance depends on the business requirements and intended calculations.

## 9. Questions Requiring Client Confirmation

The following questions should be clarified before final data cleaning:

1. Should exact duplicate transaction records be removed?
2. How should conflicting transaction IDs be resolved?
3. What are the standard conversion rules for Qtl, Bori and Kg?
4. What is the standard unit for RATE?
5. What formula should be used to validate transaction AMOUNT?
6. How should missing MARKET, OIL_PCT and MOISTURE values be handled?
7. What is the official mapping of transaction types into purchase and sales categories?
8. What is the approved oil-price normalization formula for the 42% oil basis?

## 10. Generated Investigation Reports

The following reports have been generated in `data/clean/`:

- `data_quality_summary.csv`
- `invalid_dates.csv`
- `date_mismatches.csv`
- `conflicting_transactions.csv`
- `exact_duplicate_candidates.csv`
- `duplicate_summary.csv`
- `amount_ratio_investigation.csv`

These files support the findings documented in this report.

## 11. Next Steps

1. Obtain client confirmation for unresolved business rules.
2. Finalize duplicate-handling and conflict-resolution policies.
3. Establish standard quantity and rate conventions.
4. Implement approved data-cleaning rules.
5. Generate the cleaned transaction dataset.
6. Load validated data into DuckDB.
7. Begin SQL-based business metric development.

---

**Current Conclusion**

The initial data inspection and validation stage has been completed successfully.

All transaction dates passed validation. Duplicate candidates and conflicting transaction records have been identified and documented.

The next stage depends on confirmation of the outstanding business rules to ensure that financial calculations and analytics are accurate and consistent.

**Prepared for:** HarvestIQ Project Team