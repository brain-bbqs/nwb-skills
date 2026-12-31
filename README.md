# NWB Skills

Agent skills for working with [Neurodata Without Borders (NWB)](https://www.nwb.org/), the data standard for neurophysiology. Each skill is a folder with a `SKILL.md` file, plus the instructions and reference files that it uses. The skills are written for [Claude Code](https://docs.anthropic.com/en/docs/claude-code).

| Skill | Purpose |
|---|---|
| [nwb-convert](#nwb-convert) | Convert a lab's data to NWB and publish it on DANDI |
| [ndx-builder](#ndx-builder) | Create an NWB extension |

## Installation

All the skills are in one plugin, `nwb-skills`.

### Claude Code

Install [Claude Code](https://docs.anthropic.com/en/docs/claude-code/getting-started), then install the plugin from this repository's marketplace:

```
/plugin install nwb-skills --marketplace NeurodataWithoutBorders/nwb-skills
```

### Claude app

In the Claude app (web, desktop, or Cowork), go to [claude.ai/customize/plugins](https://claude.ai/customize/plugins), select **Add > Add marketplace**, and enter `NeurodataWithoutBorders/nwb-skills`. Then select the `nwb-skills` plugin and **Add**. It also loads in new Claude Code sessions where you are signed in with that account, including Claude Code on the web. If the skills are not there yet in a terminal session, run `/reload-plugins`.

### DANDI metadata

After an upload to DANDI, `nwb-convert` uses the `dandiset-metadata` skill, which the DANDI project maintains in [dandi/dandi-skills](https://github.com/dandi/dandi-skills). You do not have to install it: `nwb-convert` downloads it when it is missing. To use it on its own as well, follow the [installation instructions there](https://github.com/dandi/dandi-skills#installation).

### With APM

[APM](https://microsoft.github.io/apm/) installs the skills for Claude Code and for other agents, and records which version of each skill a project uses. [Install APM](https://microsoft.github.io/apm/getting-started/installation/) first, for example with `pip install apm-cli`. Then run one or both of these in the project's directory:

```bash
apm install NeurodataWithoutBorders/nwb-skills/nwb-convert --target claude
apm install NeurodataWithoutBorders/nwb-skills/ndx-builder --target claude
```

This puts the skills in `.claude/skills/`, and `nwb-convert` brings `dandiset-metadata` with it. For agents that read `.agents/skills/`, such as Codex, use `--target agent-skills`. If you use both, pass `--target claude,agent-skills` from the first install on. To install for all of your projects, add `--global`.

To choose a version, add it to the name: `NeurodataWithoutBorders/nwb-skills/ndx-builder#0.1.0`. In `apm.yml`, the same dependency is `{git: NeurodataWithoutBorders/nwb-skills, path: ndx-builder, ref: 0.1.0}`. The `ref` can also be a range such as `^0.1.0` or a full commit SHA. Each skill is its own package, so install the skills you want rather than the repository as a whole.

## Available Skills

### nwb-convert

Convert neurophysiology data to [NWB](https://www.nwb.org/) format and publish on [DANDI](https://dandiarchive.org/). This skill acts as an expert NWB conversion specialist, guiding you through the entire conversion process:

1. **Experiment Discovery** - Understand your data modalities, recording systems, and file organization
2. **Data Inspection** - Automatically inspect files to identify formats, channels, and structure
3. **Metadata Collection** - Gather required NWB metadata (subject, session, devices, electrodes)
4. **Synchronization** - Analyze and plan temporal alignment across data streams
5. **Code Generation** - Generate a complete, pip-installable conversion repo using [NeuroConv](https://neuroconv.readthedocs.io/)
6. **Ontology Annotation** - Link species, strain, brain regions, body parts, institution, and experimenters to ontologies and registries (NCBITaxon, RRID, Allen atlases, UBERON, ROR, ORCID) inside each file. Also describe the values of categorical columns (trial outcomes, event codes) with a `MeaningsTable` and annotate them with HED.
7. **Testing & Validation** - Convert one session, then every session, validate with NWB Inspector, and fix issues iteratively
8. **Local Notebooks** - Write a review notebook per data stream and a demo notebook that load the converted files
9. **DANDI Upload** - Organize and upload validated NWB files to the DANDI Archive
10. **DANDI Metadata** - Fill in authors, funding, publications, and subject terms with the `dandiset-metadata` skill from [dandi/dandi-skills](https://github.com/dandi/dandi-skills)
11. **Example Notebook** - Write a streaming example notebook and submit it to dandi/example-notebooks

**Supported modalities:**
- Extracellular electrophysiology (SpikeGLX, OpenEphys, Intan, Blackrock, Neuralynx, Plexon, TDT, Axona)
- Spike sorting (Kilosort, Phy, SpykingCircus, MountainSort, YASS, Combinato)
- Calcium imaging (ScanImage, Scanbox, Bruker, MicroManager, Miniscope, Hamamatsu)
- Segmentation (Suite2p, CaImAn, EXTRACT, CellPose)
- Behavior (DeepLabCut, SLEAP, FicTrac, video, custom formats)
- Intracellular electrophysiology (ABF, WinWCP)

**Usage:**
```
/nwb-convert /path/to/your/data
```

Or simply describe what you want to convert:
- *"I have SpikeGLX recordings with Kilosort sorting and behavioral data from a VR task"*
- *"Convert my two-photon calcium imaging data with Suite2p segmentation to NWB"*
- *"Help me publish my electrophysiology dataset on DANDI"*

**Knowledge base includes:**
- Specifications of NeuroConv's interfaces, refreshed from the installed NeuroConv
- The scaffold every conversion repo has (cookiecutter template)
- A cookbook of converter patterns, custom interfaces, and metadata from real CatalystNeuro conversion repos
- Temporal alignment for each synchronization pattern, and readers for MATLAB, text, and pickle files
- NWB best practices, each tied to the NWB Inspector check that reports it
- Guides for PyNWB types and NDX extensions (pose, fiber photometry, optogenetics, anatomical localization)
- Ontology annotation with HERD, and value meanings with HED

### ndx-builder

Create a [Neurodata Extension (NDX)](https://nwb-extensions.github.io/) for data that the core NWB types do not cover. The skill guides you through the following steps:

1. **Requirements** - Establish what the extension needs to store and whether an existing type already covers it
2. **Design** - Choose the new types, their base types, and their fields
3. **Scaffolding** - Create the repository from [ndx-template](https://github.com/nwb-extensions/ndx-template)
4. **Spec Definition** - Write the extension specification
5. **API Implementation** - Write the Python classes
6. **Testing** - Test the classes and reading and writing files
7. **Documentation** - Document the extension
8. **Publishing** - Release to PyPI and the NDX Catalog

**Usage:**
```
/ndx-builder ndx-my-extension
```

## Development

Each skill has an `apm.yml` with its version, authors, license, and dependencies. When you change what a skill does, raise the `version` there in the same pull request: the major version if people have to change how they use the skill, the minor version for new or changed behavior, and the patch version for a clarification. Also raise the version of its plugin in `.claude-plugin/marketplace.json`. A plugin that holds only that skill has the same version.

Merging a new version to `main` releases it. The [tag-skills](.github/workflows/tag-skills.yml) workflow creates the tag that APM looks for, `<skill>--v<version>`, so do not create these tags by hand. Do not tag the repository as a whole either (`v0.1.0` or `0.1.0`), because APM would take that for a version of every skill. A tag is never moved, so if another pull request has released your version in the meantime, raise it again before you merge. Otherwise people who install by version do not get your change.

A new skill needs an `apm.yml` that starts at `0.1.0`, a place in `.claude-plugin/marketplace.json`, and a section in this README. To check the packages by installing them with APM:

```bash
pip install -r tests/apm/requirements.txt
pytest tests/apm
```

The tests for `nwb-convert` are described in [tests/nwb-convert/README.md](tests/nwb-convert/README.md).

Every pull request runs these checks, which you can run yourself with [tox](https://tox.wiki/) and Python 3.12:

```bash
tox -e validate,security-static,security-deps
```

| Environment | What it checks |
|---|---|
| `validate` | Skill frontmatter, links to bundled files, the plugin marketplace, and every bundled file for prompt injection phrases, invisible characters, downloads piped into a shell, secrets outside code blocks, and home directory paths ([ci/validate_skills.py](ci/validate_skills.py)) |
| `security-static` | [Cisco's skill-scanner](https://github.com/cisco-ai-defense/skill-scanner), for prompt injection, data exfiltration, and unsafe commands. High and critical findings fail. Reviewed false positives are in [ci/scan-policy.yaml](ci/scan-policy.yaml). |
| `security-deps` | Known vulnerabilities in the packages that the checks install |
| `security-llm` | A read-only review of each skill by Claude, using the prompt in [ci/skill-security-review.md](ci/skill-security-review.md). It needs Claude Code and `ANTHROPIC_API_KEY`, so CI does not run it. For a change from outside the project, run it from a checkout of `main` on the skills in the pull request's checkout, so that the change cannot alter the review or read the key: `tox -e security-llm -- /path/to/pr/nwb-convert /path/to/pr/ndx-builder` |

Passing checks do not guarantee that a skill is safe. The checks are adapted from [con/skills](https://github.com/con/skills).

These skills were developed by [CatalystNeuro](https://www.catalystneuro.com/) in [catalystneuro/claude-skills](https://github.com/catalystneuro/claude-skills) and moved here with their commit history. Earlier pull requests and issues are in that repository.

## License

MIT
