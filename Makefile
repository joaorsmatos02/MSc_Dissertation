PIC_DIR = PIC
PIC_PRESENTATION_DIR = $(PIC_DIR)/Presentation
THESIS_DIR = Thesis
EXPANDED_ABSTRACT_DIR = $(THESIS_DIR)/ExpandedAbstract

.PHONY: all pic presentation thesis expanded_abstract clean

all: pic pic_presentation thesis expanded_abstract

pic:
	$(MAKE) -C $(PIC_DIR)

pic_presentation:
	$(MAKE) -C $(PIC_PRESENTATION_DIR)

thesis:
	$(MAKE) -C $(THESIS_DIR)

expanded_abstract:
	$(MAKE) -C $(EXPANDED_ABSTRACT_DIR)

clean:
	$(MAKE) -C $(PIC_DIR) clean
	$(MAKE) -C $(PIC_PRESENTATION_DIR) clean
	$(MAKE) -C $(THESIS_DIR) clean
	$(MAKE) -C $(EXPANDED_ABSTRACT_DIR) clean
