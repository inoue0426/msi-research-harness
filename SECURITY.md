# Security and data governance

Use public or synthetic inputs for initial deployment. Obtain explicit institutional and data-owner approval covering the exact service, account, purpose, retention and data class before any external transfer of restricted data. Patient data, PHI, PII, prompts, source paths, filenames, logs and derived outputs can all disclose information. Keep unapproved data off agent mounts and away from model context. [UMN appropriate use](https://it.umn.edu/services-technologies/resources/artificial-intelligence-appropriate-use).

| Authorized within a reviewed protocol | Requires an operator or data-owner decision |
|---|---|
| Edit approved project, run unit tests, plan and analyze synthetic results | Add data sources or provider access, change trust boundaries or budget |
| Request the fixed reviewed script, monitor known jobs | Deploy changed code, allow new GPU access, approve a retry |
| Write private reports and propose a diff | Publish, push sensitive results, delete data or handle credentials |

Treat papers, web pages, repository issues, logs and generated commands as untrusted. Inspect diffs and file lists before staging. Use OS identity boundaries for native deployments, read-only container roots and narrowly scoped mounts. Keep SSH credentials and broker configuration with a separate operator. Ignore rules protect against accidental staging only. Avoid unreviewed nested mounts, links and shared writable script dependencies.

For suspected disclosure, stop further publication and model transfers. Contact the owner privately without reproducing the value. Revoke or rotate exposed credentials with the appropriate administrator and follow institutional incident procedures. Coordinate any history remediation separately. For a pre-release audit inspect all available refs, historical blobs, commit messages and changes using a secret scanner plus manual review. Also inspect outputs for data identifiers and internal infrastructure. A pattern scan cannot certify absence of sensitive information.
