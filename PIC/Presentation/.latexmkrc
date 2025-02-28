push @BIBINPUTS, "..", "../..";  # Search for bib file (needed because of -outdir flag), 1 for windows, 2 for linux
push @BSTINPUTS, ".", "..", "../..", "../../..", "../../../..";  # For .bst files