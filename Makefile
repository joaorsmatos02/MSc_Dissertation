PIC_DIR = PIC
PIC_PRESENTATION_DIR = $(PIC_DIR)/Presentation
THESIS_DIR = Thesis
EXTENDED_ABSTRACT_DIR = $(THESIS_DIR)/ExtendedAbstract
THESIS_PRESENTATION_DIR = $(THESIS_DIR)/Presentation

.PHONY: all pic presentation thesis extended_abstract thesis_presentation clean

all: pic pic_presentation thesis extended_abstract thesis_presentation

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

clean:
	$(MAKE) -C $(PIC_DIR) clean
	$(MAKE) -C $(PIC_PRESENTATION_DIR) clean
	$(MAKE) -C $(THESIS_DIR) clean
	$(MAKE) -C $(EXTENDED_ABSTRACT_DIR) clean
	$(MAKE) -C $(THESIS_PRESENTATION_DIR) clean
