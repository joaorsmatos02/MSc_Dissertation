PIC_DIR = PIC
PIC_PRESENTATION_DIR = $(PIC_DIR)/Presentation
THESIS_DIR = Thesis
EXTENDED_ABSTRACT_DIR = $(THESIS_DIR)/ExtendedAbstract
THESIS_PRESENTATION_DIR = $(THESIS_DIR)/Presentation

.PHONY: all pic presentation thesis extended_abstract thesis_presentation get clean

all: pic pic_presentation thesis extended_abstract thesis_presentation
get: all

pic:
	$(MAKE) -C $(PIC_DIR)

pic_presentation:
	$(MAKE) -C $(PIC_PRESENTATION_DIR)

thesis:
	$(MAKE) -C $(THESIS_DIR)

extended_abstract:
	$(MAKE) -C $(EXTENDED_ABSTRACT_DIR)

thesis_presentation:
	$(MAKE) -C $(THESIS_PRESENTATION_DIR)

get:
	mkdir -p outputs
	cp PIC/output/main.pdf outputs/PIC.pdf
	cp PIC/Presentation/output/beamer.pdf outputs/PIC_presentation.pdf
	cp Thesis/output/main.pdf outputs/Thesis.pdf
	cp Thesis/Presentation/output/beamer.pdf outputs/Thesis_presentation.pdf
	cp Thesis/ExtendedAbstract/output/extended_abstract.pdf outputs/Thesis_extended_abstract.pdf

clean:
	$(MAKE) -C $(PIC_DIR) clean
	$(MAKE) -C $(PIC_PRESENTATION_DIR) clean
	$(MAKE) -C $(THESIS_DIR) clean
	$(MAKE) -C $(EXTENDED_ABSTRACT_DIR) clean
	$(MAKE) -C $(THESIS_PRESENTATION_DIR) clean
	rm -rf outputs/
