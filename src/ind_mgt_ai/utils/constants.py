import re

from models.compliance import ECTDSection

eCTD_sections: list[ECTDSection] = [
    ECTDSection(id="1.1", label="1.1 Cover Letter"),
    ECTDSection(id="1.2", label="1.2 Form FDA 1571"),
    ECTDSection(id="1.3", label="1.3 Table of Contents"),
    ECTDSection(id="1.4", label="1.4 Introductory Statement"),
    ECTDSection(id="1.5", label="1.5 Investigator's Brochure"),
    ECTDSection(id="1.6", label="1.6 Protocol and Amendments"),
    ECTDSection(id="1.7", label="1.7 Informed Consent Forms"),
    ECTDSection(id="1.8", label="1.8 Other Supporting Documents"),
    ECTDSection(id="2.1", label="2.1 CTD Table of Contents"),
    ECTDSection(id="2.2", label="2.2 Introduction to CTD"),
    ECTDSection(id="2.3", label="2.3 Quality Overall Summary"),
    ECTDSection(id="2.4", label="2.4 Nonclinical Overview"),
    ECTDSection(id="2.5", label="2.5 Clinical Overview"),
    ECTDSection(id="3.1", label="3.1 Module 3 Table of Contents"),
    ECTDSection(id="3.2", label="3.2 Body of Data"),
    ECTDSection(id="4.1", label="4.1 Module 4 Table of Contents"),
    ECTDSection(id="4.2", label="4.2 Study Reports"),
    ECTDSection(id="5.1", label="5.1 Module 5 Table of Contents"),
    ECTDSection(id="5.2", label="5.2 Tabular Listing"),
    ECTDSection(id="5.3", label="5.3 Clinical Study Reports"),
]

HDR_RE = re.compile(r"^(\d+(?:\.\d+)*\s+[^\n]+|[A-Z][A-Z\s\-/]{6,})$")
