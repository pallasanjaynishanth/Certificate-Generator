# Security Policy

## Supported Versions

Version 1.0.0 is the planned initial public release.

## Implemented Security Controls

- File signature validation.
- Upload size restrictions.
- PDF structure and safety validation.
- Spreadsheet archive validation.
- Participant record limits.
- Safe output filenames.
- Private generation directories.
- Concurrent generation limits.
- Temporary archive expiration.
- Restricted user-facing error information.

## Privacy

Certify Studio does not require a persistent database.

Uploaded files are processed by the application server.
Generated archives are temporarily stored for download.

Hosting providers may maintain separate logging and
data retention policies.

## Vulnerability Reporting

Report vulnerabilities privately through the GitHub
repository security reporting feature when available.

Do not disclose sensitive participant information,
credentials or exploitable vulnerability details
in public issues.

## Deployment Recommendations

- Enable HTTPS.
- Maintain updated dependencies.
- Configure server resource limits.
- Monitor memory and disk usage.
- Apply appropriate request rate limits.
- Protect sensitive server logs.

## Security Limitations

The application has undergone local automated security
testing but has not undergone an independent security audit.

Local testing does not guarantee protection against
all possible attacks.
