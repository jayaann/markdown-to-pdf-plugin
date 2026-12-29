# Publishing and Release Checklist

Public repository and community marketplace:
https://github.com/jayaann/markdown-to-pdf-plugin.

Keep implementation, installation, publication, submission, and directory
acceptance as separate milestones. A GitHub push is not an official directory
submission or a tagged GitHub release.

## Before a release

1. Run the unit/integration suite, Ruff lint, and Ruff formatting checks.
2. Inspect a multi-page PDF, including images, tables, code, and every page footer.
3. Test the launcher from a folder outside the checkout.
4. Validate the plugin and marketplace with the installed Claude CLI:

```powershell
claude plugin validate . --strict
claude plugin validate . --profile directory --strict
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

Follow the current official requirements rather than assuming this checklist is
permanent:

- https://code.claude.com/docs/en/plugins/publish
- https://claude.com/docs/plugins/platform-support
- https://claude.com/docs/plugins/pre-submission-checklist
- https://claude.ai/directory/manage

The documentation checked on December 28, 2026 requires a paid claude.ai plan for
submission. Organization roles and verification may affect eligible components.
The directory portal is distinct from the `claude-plugins-official` marketplace.

Before submitting, test dependency setup, browser execution, and output delivery
on each advertised app. A skill loading on a platform does not prove that the
renderer can run there. This release targets Claude Code first.

Record the submission date, review feedback, and accepted/published state. Do not
mark the project published merely because local validation passed.
