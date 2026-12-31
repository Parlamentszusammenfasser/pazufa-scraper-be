---
status: accepted
date: 2026-12-29
---

# Derive flags and environment variables from the config

## Context and Problem Statement

Some settings were only flags, others only environment variables, and each of them had to be added in several places. Settings should be
available as both, with the same name.

## Considered Options

* Describe the settings in `Config` and derive the rest with argparse
* pydantic-settings
* click

## Decision Outcome

Chosen option: "Describe the settings in `Config`", because it fits our rules without workarounds. pydantic-settings is already installed as a
dependency of litellm, but its `--help` does not show the environment variables, and it needs extra code to ignore a variable for `--full` and to
treat an empty flag as not set. A flag wins over the environment variable. `--full` has no variable, because a forgotten one would process
everything in every run.

### Consequences

* Good, because a new setting is a single field. With click, it would be a field and an option.
* Bad, because we maintain about 100 lines on our own.
* Good, because secrets are marked in `Config` and get no flag, so they do not end up in the shell history and the process list.
