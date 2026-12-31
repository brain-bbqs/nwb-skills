# NWB Skills

Agent skills for working with [Neurodata Without Borders (NWB)](https://www.nwb.org/), the data standard for neurophysiology. Each skill is a folder with a `SKILL.md` file, plus the instructions and reference files that it uses. The skills are written for [Claude Code](https://docs.anthropic.com/en/docs/claude-code).

| Skill | Purpose |
|---|---|
| [nwb-convert](#nwb-convert) | Convert a lab's data to NWB and publish it on DANDI |
| [ndx-builder](#ndx-builder) | Create an NWB extension |

## Installation

All the skills are in one plugin, `nwb-skills`.

### Claude Code

Install [Claude Code](https://docs.anthropic.com/en/docs/claude-code/getting-started), then add this repository as a plugin marketplace and install the plugin:

```
/plugin marketplace add NeurodataWithoutBorders/nwb-skills
/plugin install nwb-skills@nwb-skills
```

### Claude app

In the Claude app (web, desktop, or Cowork), go to [claude.ai/customize/plugins](https://claude.ai/customize/plugins), select **Add > Add marketplace**, and enter `NeurodataWithoutBorders/nwb-skills`. Then select the `nwb-skills` plugin and **Add**. It also loads in new Claude Code sessions where you are signed in with that account, including Claude Code on the web. If the skills are not there yet in a terminal session, run `/reload-plugins`.

### DANDI metadata

After an upload to DANDI, `nwb-convert` uses the `dandiset-metadata` skill, which the DANDI project maintains in [dandi/dandi-skills](https://github.com/dandi/dandi-skills). You do not have to install it: `nwb-convert` downloads it when it is missing. To use it on its own as well, follow the [installation instructions there](https://github.com/dandi/dandi-skills#installation).

### Upgrading from the separate plugins

`nwb-convert` and `ndx-builder` used to be separate plugins in this marketplace. To switch to the combined one in Claude Code, run the following commands and start a new session:

```
/plugin marketplace update nwb-skills
/plugin install nwb-skills@nwb-skills
```

`/nwb-convert` and `/ndx-builder` work as before. The full names are now `/nwb-skills:nwb-convert` and `/nwb-skills:ndx-builder`.

The `dandiset-metadata` plugin that came with `nwb-convert` is no longer in this marketplace and stops loading. Remove it with `/plugin uninstall dandiset-metadata@nwb-skills`. To keep using the skill on its own, see [DANDI metadata](#dandi-metadata).

In the Claude app, select **Check for updates** for this marketplace, add `nwb-skills`, and remove the old plugins.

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

The tests for `nwb-convert` are described in [tests/nwb-convert/README.md](tests/nwb-convert/README.md).

These skills were developed by [CatalystNeuro](https://www.catalystneuro.com/) in [catalystneuro/claude-skills](https://github.com/catalystneuro/claude-skills) and moved here with their commit history. Earlier pull requests and issues are in that repository.

## License

MIT
