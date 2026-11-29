<div align="center">

# Certify Studio

### Intelligent Bulk Certificate Generation System

Transform a single certificate template and participant spreadsheet
into personalized, downloadable PDF certificates.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Web_App-FF4B4B?logo=streamlit)
![Tests](https://img.shields.io/badge/Tests-143_Passed-brightgreen)
![License](https://img.shields.io/badge/License-AGPL_v3-blue)
![Version](https://img.shields.io/badge/Version-1.0.0-orange)
![Deployment](https://img.shields.io/badge/Deployment-Pending-yellow)

**Fast | Secure | Customizable | Open Source**

</div>

---

## Overview

Certify Studio is an open-source bulk certificate generation
application designed to automate the creation of personalized
PDF certificates for educational institutions, organizations,
workshops, conferences, competitions and professional events.

Instead of manually editing hundreds of certificates,
users can upload a single PDF template and a participant
spreadsheet to generate personalized certificates automatically.

The system preserves the original certificate design wherever
possible while replacing dynamic placeholders with participant
names and unique certificate IDs.

No paid APIs, database or generative AI service is required.

## Problem Statement

Traditional certificate generation involves repetitive manual
editing, which introduces several challenges:

- Time-consuming certificate personalization.
- Incorrect participant names and certificate IDs.
- Inconsistent font styles and alignment.
- Duplicate filenames.
- Difficulty processing large participant lists.
- High memory consumption during bulk PDF generation.
- Dependence on paid certificate generation platforms.

Certify Studio addresses these challenges through automated
PDF processing, intelligent font matching, adaptive text
fitting and optimized batch generation.

## Key Features

| Feature | Description |
|---|---|
| Bulk Generation | Generate personalized certificates from a participant spreadsheet. |
| Canva Compatibility | Supports searchable PDF templates exported from Canva. |
| Placeholder Detection | Automatically detects NAME and ID placeholders. |
| Smart Font Engine | Identifies embedded fonts and searches supported font sources. |
| Custom Fonts | Supports authorized TTF and OTF font uploads. |
| Adaptive Text Fitting | Automatically adjusts text size to fit available space. |
| Live Preview | Preview personalized certificates before bulk generation. |
| Excel and CSV Support | Import participant information from XLSX and CSV files. |
| Data Validation | Detect missing values and duplicate certificate IDs. |
| Duplicate Name Handling | Generate unique filenames for participants with identical names. |
| PDF Optimization | Supports Original, Balanced and Maximum compression modes. |
| ZIP Download | Download generated certificates in a single archive. |
| Split ZIP Archives | Divide large certificate batches into smaller archives. |
| Progress Tracking | Monitor certificate generation progress. |
| Generation Reports | View successful and failed certificate generation results. |
| Sample Resources | Download dynamically generated demonstration files. |
| Temporary File Cleanup | Automatically expire completed temporary generation jobs. |
| Security Validation | Validate uploaded files before processing. |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Interface]

    B --> C[PDF Template Upload]
    B --> D[Excel or CSV Upload]

    C --> E[PDF Security Validation]
    D --> F[Spreadsheet Validation]

    E --> G[Placeholder Detection]
    F --> H[Participant Processing]

    G --> I[Smart Font Engine]
    I --> J[Adaptive Text Fitting]

    H --> K[Certificate Generator]
    J --> K

    K --> L[Certificate Validation]
    L --> M[PDF Optimization]
    M --> N[Disk-Based Bulk Processing]
    N --> O[ZIP Archive Generation]
    O --> P[Download Results]
```

## Application Workflow

```mermaid
flowchart LR
    A[Upload Template] --> B[Upload Participants]
    B --> C[Validate Data]
    C --> D[Configure Fonts]
    D --> E[Preview]
    E --> F[Generate]
    F --> G[Download ZIP]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Core application development |
| Streamlit | Interactive web interface |
| PyMuPDF | PDF analysis, manipulation and rendering |
| Pandas | Participant data processing |
| OpenPyXL | Excel spreadsheet processing |
| FontTools | Font metadata and character analysis |
| Pillow | Image processing and previews |
| Pytest | Automated software testing |
| psutil | Performance and memory benchmarking |
| Git and GitHub | Version control and source distribution |

## Smart Font Engine

The Smart Font Engine helps preserve the visual consistency
of the original certificate template.

Font resolution includes:

1. User-authorized custom fonts.
2. Embedded PDF fonts with sufficient character coverage.
3. Matching fonts from the local font library.
4. Supported downloadable open-source fonts.
5. Standard fallback fonts when explicitly permitted.

The system checks whether the selected font contains the
characters required by participant names and certificate IDs.

If text exceeds the configured boundaries, adaptive text
fitting reduces the font size while maintaining alignment.

Font availability depends on the deployment environment
and the supported font catalog.

## Template Requirements

Create a certificate template using Canva or another
PDF-compatible design application.

Include the following exact placeholders:

| Placeholder | Purpose |
|---|---|
| `{{NAME}}` | Participant name |
| `{{ID}}` | Unique certificate ID |

The template must:

- Be a searchable, single-page PDF.
- Contain both placeholders as selectable text.
- Not be password protected.
- Not be flattened into a single image.
- Use horizontal placeholders.
- Meet the application's upload and security limits.

## Participant Spreadsheet Format

The application supports XLSX and CSV files.

Example:

| Participant Name | Certificate ID |
|---|---|
| Alex Morgan | DEMO001 |
| Jordan Taylor | DEMO002 |
| Sam Parker | DEMO003 |

Certificate IDs must be unique.

Duplicate participant names are permitted because the
application automatically creates unique output filenames.

## Generated Output

Example archive structure:

```text
Certificates.zip
├── Alex Morgan.pdf
├── Jordan Taylor.pdf
└── Sam Parker.pdf
```

Each certificate contains the participant's name and
certificate ID.

The certificate ID is not included in the filename.

For duplicate participant names:

```text
Alex Morgan.pdf
Alex Morgan_2.pdf
Alex Morgan_3.pdf
```

## Performance Optimization

Certify Studio uses several techniques to improve performance:

- Prepare the certificate template once per batch.
- Reuse processed placeholder information.
- Reuse resolved font configurations.
- Avoid repeated template analysis.
- Generate certificates individually.
- Store large generation results on disk.
- Validate generated PDF documents.
- Optimize PDF resources and images.
- Support configurable archive splitting.

## Performance Benchmarks

The following results were recorded during local development.

### Standard Sample Template

Disk-based generation using Original quality mode:

| Certificates | Generation Time | Peak Memory | ZIP Size |
|---:|---:|---:|---:|
| 10 | 0.193 s | 139.96 MB | 0.81 MB |
| 100 | 1.983 s | 141.57 MB | 8.14 MB |
| 500 | 5.558 s | 141.40 MB | 40.71 MB |
| 1,000 | 13.770 s | 143.69 MB | 81.41 MB |

### Large Canva Template

Original quality mode:

| Certificates | Generation Time | Peak Memory | ZIP Size |
|---:|---:|---:|---:|
| 10 | 1.469 s | 220.23 MB | 40.43 MB |
| 50 | 3.425 s | 252.55 MB | 202.13 MB |
| 100 | 6.042 s | 276.79 MB | 404.26 MB |

### Memory Optimization Comparison

Comparison for 100 certificates using the large Canva template:

| Metric | Previous Engine | Disk-Based Engine |
|---|---:|---:|
| Generation Time | 6.399 s | 6.042 s |
| Peak Memory | 649.89 MB | 276.79 MB |
| Additional Memory | 418.70 MB | 39.27 MB |

Measured improvements:

- Approximately 57.4% reduction in peak memory.
- Approximately 90.6% reduction in additional memory.

### PDF Compression Comparison

Comparison for 50 certificates using the large Canva template:

| Metric | Original | Maximum Compression |
|---|---:|---:|
| Generation Time | 3.425 s | 2.181 s |
| Peak Memory | 252.55 MB | 166.84 MB |
| ZIP Size | 202.13 MB | 64.26 MB |

Maximum compression reduced the archive size by
approximately 68.2% in this benchmark.

Actual performance depends on hardware, template complexity,
fonts, compression settings and deployment resources.

These are historical local benchmark results, not guaranteed
cloud performance measurements.

## PDF Quality Modes

| Mode | Description |
|---|---|
| Original | Lossless resource optimization with original image quality. |
| Balanced | Reduces image size while maintaining reasonable visual quality. |
| Maximum | More aggressive image compression for smaller downloads. |

Maximum compression may reduce image quality.

Users should preview and inspect representative output
before distributing compressed certificates.

## Security and Privacy

Implemented safeguards include:

- File signature validation.
- Upload size restrictions.
- PDF page and dimension limits.
- Password-protected PDF rejection.
- Unsafe PDF feature detection.
- Spreadsheet structure validation.
- XLSX archive safety checks.
- ZIP path traversal protection.
- Participant row limits.
- Unique private generation directories.
- Session-specific generation results.
- Concurrent generation limits.
- Temporary archive expiration.
- Safe output filename generation.
- Restricted error information in the user interface.
- Dependency vulnerability auditing during development.

### Current Application Limits

| Resource | Limit |
|---|---:|
| PDF template | 20 MiB |
| Excel or CSV file | 10 MiB |
| Custom font file | 10 MiB |
| Participant records | 2,000 |
| PDF template pages | 1 |
| Concurrent bulk generation jobs per process | 2 |
| Completed job retention | Approximately 1 hour |
| Single archive download limit | 128 MiB |

Large batches may require split ZIP archives.

Certify Studio does not require a database.

Uploaded data is processed by the application server.
Generated archives are stored temporarily for downloading.

Hosting providers may maintain their own infrastructure
logs and data retention policies.

The application has undergone local security testing,
but has not undergone an independent security audit.

## Installation

### Prerequisites

- Python 3.11
- Git
- Internet access for dependency installation
- Optional internet access for supported font downloads

### Clone the Repository

```bash
git clone https://github.com/pallasanjaynishanth/Certificate-Generator.git
cd Certificate-Generator
```

### Windows Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools
python -m pip install -r requirements.txt
```

### Linux and macOS Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools
python -m pip install -r requirements.txt
```

### Start the Application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal.

The default Streamlit address is:

```text
http://localhost:8501
```

## How to Use

1. Open the application.
2. Navigate to the Workspace.
3. Upload a supported certificate PDF.
4. Upload an Excel or CSV participant file.
5. Validate participant names and certificate IDs.
6. Review detected placeholders.
7. Configure fonts and text boundaries.
8. Generate a personalized preview.
9. Select the PDF quality mode.
10. Choose single or split ZIP output.
11. Generate certificates.
12. Download the resulting archive.

Sample templates and participant spreadsheets are available
from the application's Sample Files section.

## Project Structure

```text
Certificate-Generator/
│
├── .streamlit/
│   └── config.toml
│
├── assets/
│   └── style.css
│
├── components/
│   ├── advanced_bulk.py
│   ├── bulk_generation.py
│   ├── certificate_preview.py
│   ├── font_settings.py
│   ├── sample_resources.py
│   └── welcome.py
│
├── core/
│   ├── bulk_generator.py
│   ├── certificate_generator.py
│   ├── disk_bulk.py
│   ├── excel_processor.py
│   ├── fast_certificate_generator.py
│   ├── font_catalog.py
│   ├── font_manager.py
│   ├── pdf_optimization.py
│   ├── placeholder_detector.py
│   ├── production_security.py
│   ├── smart_font_engine.py
│   ├── template_processor.py
│   └── text_fitter.py
│
├── scripts/
│   ├── benchmark_certificates.py
│   ├── benchmark_disk.py
│   └── install_fonts.py
│
├── tests/
├── utils/
│   └── file_utils.py
│
├── app.py
├── requirements.txt
├── requirements-dev.txt
├── LICENSE
├── NOTICE
├── THIRD_PARTY_LICENSES.md
├── README.md
└── .gitignore
```

## Automated Testing

Latest verified local regression results:

| Metric | Result |
|---|---:|
| Total Tests | 143 |
| Passed | 143 |
| Failed | 0 |
| Success Rate | 100% |
| Execution Time | 8.64 seconds |

Test coverage includes:

- Spreadsheet processing.
- Placeholder detection.
- Font management.
- Smart Font Engine.
- Adaptive text fitting.
- Individual certificate generation.
- Optimized certificate generation.
- Bulk processing.
- PDF optimization.
- Filename handling.
- Production security controls.

### Run Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests -v
```

Some font-specific tests require the corresponding
authorized font fixtures to be available locally.

Clean-checkout testing is part of the release process.

### Dependency Verification

```bash
python -m pip check
python -m pip_audit
```

## Real-World Applications

Certify Studio can be used by:

- Universities and colleges.
- Technical clubs and student communities.
- Workshop organizers.
- Hackathon organizers.
- Conference management teams.
- Training institutions.
- Corporate learning departments.
- Competition organizers.
- Event management organizations.

## Advantages

- Reduces repetitive manual work.
- Improves certificate personalization consistency.
- Handles large participant lists.
- Supports existing PDF certificate designs.
- Reduces memory requirements during bulk generation.
- Provides configurable PDF compression.
- Does not require paid external APIs.
- Can be self-hosted.
- Provides publicly inspectable source code.

## Current Limitations

- Supports single-page PDF certificate templates.
- Requires searchable text placeholders.
- Does not support image-only or flattened placeholders.
- Exact font matching depends on font availability.
- Complex scripts and unusual font formats may require
  additional compatibility testing.
- Cloud performance depends on hosting resource limits.
- Certificate IDs are personalized identifiers, not
  cryptographic authenticity proofs.
- No persistent certificate verification database.
- No built-in email delivery service.
- No independent production security audit.

## Future Enhancements

- QR-code-based certificate verification.
- Public certificate verification portal.
- Multi-page certificate support.
- Multiple customizable placeholders.
- Email-based certificate distribution.
- Drag-and-drop certificate designer.
- Certificate template management.
- Multilingual font improvements.
- REST API integration.
- Distributed background generation.
- Optional administrative dashboards.
- Enhanced resource quotas and monitoring.

These are proposed enhancements and are not currently
implemented features.

## Live Demonstration

Public deployment is planned.

The live application URL will be added after successful
cloud deployment and public release testing.

## License

Certify Studio is licensed under the
GNU Affero General Public License v3.0.

See [LICENSE](LICENSE) for the complete license text.

Third-party software and fonts remain subject to their
respective licenses.

See [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)
for additional information.

## Developer

**Sanjay Nishanth**

Computer Science and Engineering

GitHub:
https://github.com/pallasanjaynishanth

## Contributions

Contributions, bug reports and improvement suggestions
are welcome.

Please ensure that contributions respect the project's
license and third-party licensing requirements.

---

<div align="center">

### Certify Studio

**One Template. Thousands of Certificates.**

Developed with Python and Streamlit.

</div>

## Bundled and Optional Fonts

Certify Studio includes 20 verified font variants from
11 open-source Google Fonts families, with their
accompanying SIL Open Font License documents.

Glacial Indifference is not bundled because the exact
local font versions could not be verified against
the available upstream repository history.

Users may upload their own authorized font files
through the application.

Developers with authorized Glacial Indifference fonts
may place them in:

    assets/fonts/library/glacial-indifference/

Three font-specific automated tests are skipped when
their corresponding optional font files are unavailable.
