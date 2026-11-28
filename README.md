# markdown-toc-generator

A tiny zero-dependency Python CLI that generates a table of contents for a
Markdown file, with GitHub-style anchor links.

## Features

- Extracts `#`–`######` headings and renders a nested Markdown list
- Anchor slugs follow GitHub's rules (lowercase, hyphens, `-1`/`-2` for
  duplicate headings)
- Skips headings inside fenced code blocks
- Print to stdout, write to a file, or insert in place between
  `<!-- TOC -->` / `<!-- /TOC -->` markers
- `--max-depth` limits how deep the TOC goes

## Usage

```bash
# Print the TOC for a file
python toc.py README.md

# Only include headings up to level 3
python toc.py README.md --max-depth 3

# Save the TOC to a file
python toc.py README.md -o TOC.md

# Insert (or replace) the TOC inside the file itself
python toc.py README.md --in-place
```

With `--in-place`, the TOC is placed between these markers. If the markers
are absent, they are inserted right after the first heading:

```markdown
<!-- TOC -->

- [Usage](#usage)
- [Example](#example)

<!-- /TOC -->
```

## Example

Given `example.md`:

```markdown
# My Project
## Getting Started
### Install
### Configure
## Usage
```

Running `python toc.py example.md` prints:

```markdown
- [My Project](#my-project)
  - [Getting Started](#getting-started)
    - [Install](#install)
    - [Configure](#configure)
  - [Usage](#usage)
```

## Requirements

Python 3.8+ — no third-party dependencies.
