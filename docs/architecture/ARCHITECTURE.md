# Certify Studio - System Architecture

## Overview

Certify Studio uses a modular architecture that separates
the user interface, input validation, font management,
PDF processing and bulk certificate generation.

## Architecture Diagram

```mermaid
flowchart TD
    A[User Browser] --> B[Streamlit Interface]
    B --> C[Input Validation]
    C --> D[PDF Template Processor]
    C --> E[Participant Data Processor]
    D --> F[Placeholder Detection]
    F --> G[Smart Font Engine]
    G --> H[Adaptive Text Fitting]
    E --> I[Certificate Generator]
    H --> I
    I --> J[PDF Validation]
    J --> K[PDF Optimization]
    K --> L[Private Temporary Storage]
    L --> M[ZIP Archive]
    M --> N[User Download]
```

## Architecture Layers

| Layer | Responsibility |
|---|---|
| Presentation | Streamlit interface and user interaction |
| Validation | File safety and participant validation |
| Processing | Template analysis and font resolution |
| Generation | Personalized PDF creation |
| Optimization | PDF resource and image compression |
| Storage | Private temporary generation directories |
| Distribution | Single and split ZIP downloads |

## Smart Font Engine

The engine supports authorized custom fonts, embedded
PDF fonts, local fonts, supported downloadable fonts
and explicitly permitted fallback fonts.

Character coverage is checked before generation.
Adaptive text fitting adjusts font sizes to fit
configured text boundaries.

## Bulk Generation

The optimized engine prepares the template once,
reuses placeholder information, generates individual
certificates and writes results to disk-based archives.

## Storage

No persistent database is required.

The application uses session state, a supported font
cache and private temporary generation directories.

Completed generation jobs expire automatically.

## Deployment

```mermaid
flowchart LR
    A[Browser] --> B[Streamlit Server]
    B --> C[Python Backend]
    C --> D[PDF Processing]
    C --> E[Temporary Storage]
    C --> F[Supported Font Sources]
    E --> B
```

## Limitations

- Single-page searchable PDF templates.
- Font availability depends on the environment.
- Hosting-dependent memory and storage capacity.
- No persistent certificate verification database.
- No independent production security audit.

## License

GNU Affero General Public License v3.0.
