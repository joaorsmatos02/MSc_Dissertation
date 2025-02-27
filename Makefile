# Define directories
THESIS_DIR = Thesis
PIC_DIR = PIC
PIC_PRESENTATION_DIR = $(PIC_DIR)/Presentation

.PHONY: all thesis pic presentation clean

all: thesis pic pic_presentation

thesis:
	$(MAKE) -C $(THESIS_DIR)

pic:
	$(MAKE) -C $(PIC_DIR)

pic_presentation:
	$(MAKE) -C $(PIC_PRESENTATION_DIR)

clean:
	$(MAKE) -C $(THESIS_DIR) clean
	$(MAKE) -C $(PIC_DIR) clean
	$(MAKE) -C $(PIC_PRESENTATION_DIR) clean
