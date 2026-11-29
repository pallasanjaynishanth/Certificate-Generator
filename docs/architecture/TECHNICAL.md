# Certify Studio - Technical Documentation

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Application development |
| Streamlit | Web interface |
| PyMuPDF | PDF processing |
| Pandas | Participant data processing |
| OpenPyXL | Excel processing |
| Pillow | Image processing |
| FontTools | Font metadata analysis |
| Pytest | Automated testing |
| psutil | Performance benchmarking |

## Core Modules

| Module | Responsibility |
|---|---|
| template_processor.py | PDF template analysis |
| placeholder_detector.py | Placeholder detection |
| excel_processor.py | Participant data validation |
| font_manager.py | Font management |
| font_catalog.py | Supported font definitions |
| smart_font_engine.py | Intelligent font resolution |
| text_fitter.py | Adaptive text fitting |
| certificate_generator.py | Individual PDF generation |
| fast_certificate_generator.py | Optimized PDF generation |
| bulk_generator.py | Batch processing |
| disk_bulk.py | Disk-based bulk generation |
| pdf_optimization.py | PDF optimization |
| production_security.py | Security and private job management |

## Interface Components

| Component | Responsibility |
|---|---|
| welcome.py | Welcome and help pages |
| sample_resources.py | Demonstration files |
| font_settings.py | Font configuration |
| certificate_preview.py | Certificate preview |
| bulk_generation.py | Bulk generation controls |
| advanced_bulk.py | Advanced generation and downloads |

## Utility Modules

file_utils.py handles filename sanitization and
duplicate filename management.

## PDF Quality Modes

- Original: Lossless resource optimization.
- Balanced: Moderate image compression.
- Maximum: Aggressive image compression.

## Local Regression Results

| Metric | Result |
|---|---:|
| Total tests | 143 |
| Passed | 143 |
| Failed | 0 |
| Execution time | 8.64 seconds |

## Development Commands

Install dependencies:

    python -m pip install -r requirements-dev.txt

Run tests:

    python -m pytest tests -v

Check dependencies:

    python -m pip check

Audit dependencies:

    python -m pip_audit

Launch application:

    python -m streamlit run app.py

## Maintenance

New features should include automated tests.
Third-party licensing requirements must be preserved.
Dependencies should be reviewed before upgrades.
