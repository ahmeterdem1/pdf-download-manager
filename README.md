# Basic PDF download automator

This project is a simple Python CLI tool to store a persistent list of links over time,
then download them in a single command. The tool features a simple interface to add, list, 
and download PDF links. It also exposes a feature to automatically rename PDFs, if desired.

## Setup

Run the setup.sh script to setup the program. Then it should be available as a
command from terminal `links`.

## Usage

You can always call `links --help`. Other than that:

- `links add <link>`: Adds a link to the list of links to download.
- `links list`: Lists all the links currently stored. You can use "ls" and "show" as aliases for "list".
- `links download`: Downloads all the links in the list. You can use "dl" and "d" as aliases for "download". If you
add "--rename" to this command, it will try to rename all the new downloaded PDFs in the downloads directory via
the pre-configured command.
- `links flush`: Clears the list of links. You can use "clear", "reset", "rm", "delete", "del" as aliases for "clear".
- `links config`: Allows you to change configurations. You can use "cfg" as an alias for this command.
  - `--link-file <filepath>`: Changes the file where the links are stored. By default, it is `~/.stored_links.txt`.
  - `--download-dir <dirpath>`: Changes the directory where the PDFs are downloaded. By default, it is `~/downloads`.
  - `--rename-cmd <command>`: Changes the command used to rename PDFs. By default, it is not defined. We suggest commands like *rename-academic-pdf*.
