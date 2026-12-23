# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A FHIR R4 Implementation Guide (`hl7.at.fhir.elga.emed.r4`, canonical `https://fhir.hl7.at/elga/emed/r4`) for the Austrian ELGA e-Medikation, written in FHIR Shorthand (FSH) and built with SUSHI + the HL7 IG Publisher. All content (profiles, `^short` texts, narrative pages, commit messages) is in **German**.

## Build

- Install the IG Publisher once: `_updatePublisher.sh` / `_updatePublisher.bat` (puts `publisher.jar` in `input-cache/`).
- Full build (runs SUSHI, then the IG Publisher): `_genonce.sh` / `_genonce.bat`. Output: `output/index.html`, QA report: `output/qa.html` (where validation errors/warnings appear).
- FSH-only check (fast, no rendering): `sushi .` — compiles `input/fsh/**` into `fsh-generated/`. Use this to check FSH syntax and references before a full build.
- Builds work offline (`-tx n/a`), but terminology validation then is skipped.
- CI (`.github/workflows/deploy.yaml`) builds on push/PR to `main` and publishes to `HL7Austria/hl7austria.github.io` under `r4-ELGA-e-Medikation-<branch>`.

`fsh-generated/`, `output/`, `temp/`, `template/`, `input-cache/` are generated — never edit them.

## Architecture

**Configuration:** `sushi-config.yaml` is the single source for IG metadata, dependencies (`hl7.at.fhir.core.r4`, `hl7.fhir.uv.xver-r5.r4`), the page list, the menu and the artifact `groups`. Pages are managed manually: a new page in `input/pagecontent/` must be added to both `pages:` and (if visible) `menu:`. New profiles/operations should be added to the matching group. `ig.ini` points at the SUSHI-generated IG resource and the template `hl7.at.fhir.elga.ig.template#current`.

**Domain model** (`input/fsh/profiles/`):
- *Medikationsplan* = `List` (`at-elga-emed-list-medikationsplan`) whose entries are *Planeinträge* (`MedicationRequest`, `...-planeintrag`).
- *Geplante Abgabe* (prescription) = `MedicationRequest` (`...-geplanteabgabe`).
- *Durchgeführte Abgabe* (dispense) = `MedicationDispense` (`...-durchgefuehrteabgabe`).
- Planeintrag and Geplante Abgabe both derive from `at-elga-emed-medicationrequest-base`.
- Subfolders: `Bundles/` (transaction bundles for write operations + read/response bundles), `Parameters/` (output Parameters per operation), `Dosierungen/` (Dosage/Timing profiles), `Medication/` (Standard-Medikation, Wirkstoff, magistrale Zubereitung), `Stammdaten/` (Patient, Practitioner, Organization, PractitionerRole, Device).
- R5 elements are used via cross-version extensions (aliases in `input/fsh/ALIAS.fsh`, e.g. `effectiveDosePeriod`, `renderedDosageInstruction`).

**Operations** (`input/fsh/operations/`): the API is operation-based (`$plan-read`, `$plan-write`, `$reference-plan`, `$prescription-write/-discard`, `$dispense-write/-discard`, `$groupidentifier-create/-search`, history ops). Each operation typically has: an OperationDefinition, an input transaction Bundle profile, a response Bundle profile, an output Parameters profile, and an intro page in `input/pagecontent/OperationDefinition-<id>-intro.md`. Changing an operation usually means touching all of these.

**Terminology:** local ValueSets in `input/fsh/terminology/`; most codes come from the ELGA terminology server (`https://termgit.elga.gv.at/...`), referenced via aliases in `ALIAS.fsh`. Termgit "not found" warnings are suppressed in `input/ignoreWarnings.txt`.

**Examples:** `input/fsh/examples/journey/` holds a coherent patient journey (`journey-XX-YY` folders, `Plan/` with versioned Medikationsplan v1..v5 and their tx bundles). Resource IDs/URLs across journey examples are shared through aliases in `journey-reference-aliases.fsh` — reuse/extend those aliases rather than hardcoding IDs. Examples are embedded in pages via `{% fragment <Type>/<id> JSON %}`.

**Disabled files:** files ending in `.fsh_` (and `.svg_`) are intentionally excluded from the build. Do not delete or rename them without being asked.

**Narrative:** `input/pagecontent/*.md` (Jekyll/Liquid). Profile pages use `StructureDefinition-<id>-intro.md` / `-notes.md`. Most pages start with `{% include styleheader.md %}`; `schreibende-operations-allgemein.md` is a shared include for write-operation pages. Use-case pages are `Sub_UC_eMed_0X.md`.

**Diagrams:** PlantUML sources in `plantuml/` (use-case sequence diagrams `UC_eMed_*`, patient journey, interactions), Mermaid in `mermaid/`, static images in `input/images/`. Pages embed rendered SVGs via `{% include_relative plantuml/<name>.svg %}`.

## Conventions

- Artifact IDs: `at-elga-emed-<resourcetype>-<name>` (profiles, operations, valuesets); example IDs `at-emed-example-...` / `at-emed-journey-...`.
- Profile element descriptions are written as German `^short` texts; keep `MS` flags and cardinalities consistent between the base MedicationRequest profile and its children.
