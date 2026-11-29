# Certify Studio - Performance Report

## Objective

Evaluate certificate generation speed, memory consumption
and PDF archive size across different batch sizes and
optimization modes.

## Standard Template Benchmark

Disk-based generation using Original quality mode.

| Certificates | Time (s) | Peak RAM (MB) | ZIP Size (MB) |
|---:|---:|---:|---:|
| 10 | 0.193 | 139.96 | 0.81 |
| 100 | 1.983 | 141.57 | 8.14 |
| 500 | 5.558 | 141.40 | 40.71 |
| 1000 | 13.770 | 143.69 | 81.41 |

## Large Canva Template Benchmark

Original quality mode.

| Certificates | Time (s) | Peak RAM (MB) | ZIP Size (MB) |
|---:|---:|---:|---:|
| 10 | 1.469 | 220.23 | 40.43 |
| 50 | 3.425 | 252.55 | 202.13 |
| 100 | 6.042 | 276.79 | 404.26 |

## Memory Optimization

Comparison using 100 certificates from a large Canva template.

| Metric | Previous Engine | Disk-Based Engine |
|---|---:|---:|
| Generation Time | 6.399 s | 6.042 s |
| Peak Memory | 649.89 MB | 276.79 MB |
| Additional Memory | 418.70 MB | 39.27 MB |

### Improvements

- Peak memory reduction: approximately 57.41%.
- Additional memory reduction: approximately 90.62%.
- Generation time reduction: approximately 5.58%.

## PDF Compression Benchmark

Comparison using 50 certificates from a large Canva template.

| Metric | Original | Maximum Compression |
|---|---:|---:|
| Generation Time | 3.425 s | 2.181 s |
| Peak Memory | 252.55 MB | 166.84 MB |
| ZIP Size | 202.13 MB | 64.26 MB |

### Improvements

- ZIP size reduction: approximately 68.21%.
- Peak memory reduction: approximately 33.94%.
- Generation time reduction: approximately 36.32%.

## Optimization Techniques

- Template preparation reuse.
- Reusable placeholder information.
- Reusable font configurations.
- Optimized PDF generation.
- Disk-based archive processing.
- PDF resource optimization.
- Configurable image compression.
- Configurable ZIP archive splitting.

## Benchmark Limitations

These results were measured during local development.

They are historical benchmark results and do not represent
guaranteed cloud deployment performance.

Performance depends on hardware, template complexity,
font availability, compression mode and server resources.

Large archives measured by benchmark scripts may exceed
the interactive application's single-download limit.
