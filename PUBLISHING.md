# Publishing and Release Checklist

Public repository and community marketplace:
https://github.com/jayaann/markdown-to-pdf-plugin.

Keep implementation, installation, publication, submission, and directory
acceptance as separate milestones. A GitHub push is not an official directory
submission or a tagged GitHub release.

## Choose the right plugin

- The repository-root plugin, `markdown-to-pdf`, keeps the working Python
  converter available through the community marketplace.
- The separate `plugins/jayaann-markdown-pdf` plugin is instructions-only.
  It does not ship, install, fetch, or invoke the standalone converter. PDF
  creation depends on tools already available in the user's session.
- The portal rejected the root plugin's executable files for an unverified
  organization. Local directory-profile validation did not detect that account
  restriction and is not proof of eligibility.

## Before a release

1. Run the unit/integration suite, Ruff lint, and Ruff formatting checks.
2. Inspect a multi-page PDF, including images, tables, code, and every page footer.
3. Test the launcher from a folder outside the checkout.
4. Validate the plugin and marketplace with the installed Claude CLI:

```powershell
claude plugin validate . --strict
claude plugin validate .\plugins\jayaann-markdown-pdf --profile directory --strict
```

5. Test actual installation from a local marketplace using a fresh Claude config
   directory, then run the installed plugin's launcher and inspect its skill.
6. Confirm the tested operating systems and Claude surfaces in the README.
7. Synchronize the package and plugin versions. Re-run setup after updates.

Build a ZIP containing the plugin resources, but not generated PDFs, virtual
environments, or build caches:

```powershell
python .\scripts\package.py
```

The default is `dist\markdown-to-pdf-0.1.0.zip` for this version. Existing ZIPs
are not replaced; use `-o` to choose another output.

## Publish your own marketplace

1. Choose a GitHub repository and check final plugin/marketplace name availability.
2. Set `homepage` and `repository` in `.claude-plugin/plugin.json` to real,
   published URLs. Add an issue-reporting URL to the README.
3. Publish the code, MIT license, dependency metadata, sample, and setup guide.
4. Tag a versioned release.
5. Document adding that repository as a marketplace and installing
   `markdown-to-pdf@jayaann-document-tools`.
6. Test those instructions from a clean installation.

An installable community marketplace is not an Anthropic endorsement or an
official directory listing. Do not describe it as either.

## Submit to Anthropic's directory

Use these source fields for the instructions-only variant:

| Field | Value |
|---|---|
| Repository | `jayaann/markdown-to-pdf-plugin` |
| Plugin path | `plugins/jayaann-markdown-pdf` |
| Branch | `main` |

Do not submit the repository root from an unverified organization. Do not rename
scripts into text files or direct the guide to download the converter as a way
to avoid the restriction.

The instructions-only folder contains only its manifest, icon, README, license,
and skill guidance. Revalidate that folder in the portal, fix any remaining
findings, and test actual output in an authenticated session before submitting.
If the portal will not let you change the folder in an existing submission,
follow its process for a new repository-folder submission.

Follow the current official requirements rather than assuming this checklist is
permanent:

- https://code.claude.com/docs/en/plugins/publish
- https://claude.com/docs/plugins/platform-support
- https://claude.com/docs/plugins/pre-submission-checklist
- https://claude.ai/directory/manage

The documentation checked on December 28, 2026 requires a paid claude.ai plan for
submission. Organization roles and verification affect eligible components.
The directory portal is distinct from the `claude-plugins-official` marketplace.

Before submitting the guide, test PDF capability detection, content preservation,
page numbers, and output delivery on each advertised app. A skill loading on a
platform does not prove that the host can create a PDF.

If retaining bundled code for an official listing instead, the organization must
seek Verified status. The documented route is Submissions, then Help and appeals,
then Request verified in the developer portal. A paid plan and proven domain are
required, and approval is decided by Anthropic. This is separate from the
Verified label on a connector listing.

Record the submission date, review feedback, and accepted/published state. Do not
mark the project published merely because local validation passed.
