# Python Experimental Analysis Pipeline

This directory contains the Python-based evidence processing and
statistical analysis pipeline developed for the Hybrid Data
Centre-to-Cloud Connectivity dissertation.

## Purpose

The pipeline converts original experimental evidence into structured
datasets, statistical tables, and dissertation-ready figures.

The workflow is:

Raw experimental evidence  
→ `parse_results.py`  
→ processed CSV datasets  
→ `analyse_results.py`  
→ statistical tables and figures

This approach maintains traceability between the experimental evidence
and the quantitative findings presented in the dissertation.

## Structure

```text
python/
├── src/
│   ├── __init__.py
│   ├── parse_results.py
│   └── analyse_results.py
├── tests/
│   ├── __init__.py
│   ├── test_parse_results.py
│   └── test_analyse_results.py
├── requirements.txt
└── README.md