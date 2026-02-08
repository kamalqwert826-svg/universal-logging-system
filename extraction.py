import pdfplumber
import re
import pandas as pd
import logging
import os
from api_logger import api_log

#function for creating in api and local
def log_both(level, message):
    """
    Log both locally and to the API.
    level: 'debug', 'info', 'warning', 'error'
    """
    level = level.lower()
    if level == "debug":
        logging.debug(message)
    elif level == "info":
        logging.info(message)
    elif level == "warning":
        logging.warning(message)
    elif level == "error":
        logging.error(message)
    else:
        logging.info(message)  
    api_log(level, message)

# Logging Configuration
logging.basicConfig(
    level=logging.DEBUG,  
    format='%(asctime)s - %(levelname)s - %(message)s'
)
#pdf path

pdf_path = r"C:\extraction from pdf\Britto_22EC019 (1).pdf"
# Check if file exists
if not os.path.exists(pdf_path):
    log_both("error", f"PDF file does not exist at path: {pdf_path}")
    raise FileNotFoundError(f"PDF file not found: {pdf_path}")

#extract text using pdfplumber
all_text = ""
try:
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            text = page.extract_text()
            if text:
                all_text += text + "\n"
    print(all_text)
    #log_both("info","All PDF text extracted successfully")
except Exception as e:
    log_both("error", f"Failed to read PDF: {e}")
    raise

#log_both("debug", f"Text preview: {all_text[:1000]}")

#regex patterns
Basic_details_pattern = r"(?P<NAME>[A-z\.\s]{0,12})\n([\+\d\s\:A-z]+\-*)(?P<PHONENUMBER>[\d]{10})\s\|\s(Email\s*\:\s(?P<EMAILADDRESS>[A-z\.\d\@]+))"
mark_percentage = r"(CGPA\s(?P<CGPA>[\d\.]+))"
technical_skills = r"([TECHNICAL]*\s*SKILLS\n[Programming\s\&]*[A-z\:]*\s*)(?P<LANGUAGESKNOWN>[A-z]+\,*\s\|*\s*[A-z]+[\s\,]*[A-z]+\n)(([A-z]+\s[A-z]+\s(?P<QUERYLANGUAGE>[A-z]+))\n([A-z]+\s[A-z]+\s(?P<WEBTECHNOLOGIES>[A-z]+\s\|\s[A-z]+)))*"
basic_details_match = re.search(Basic_details_pattern, all_text)
cgpa_match = re.search(mark_percentage, all_text)
technical_skills_match = re.search(technical_skills, all_text)

# Basic Details
if basic_details_match:
    log_both("debug", f"Name: {basic_details_match.group('NAME')}")
    log_both("debug", f"Phone: {basic_details_match.group('PHONENUMBER')}")
    log_both("debug", f"Email: {basic_details_match.group('EMAILADDRESS')}")
else:
    log_both("warning","Basic details NOT matched")

# CGPA
if cgpa_match:
    log_both("debug", f"CGPA: {cgpa_match.group('CGPA')}")
else:
    log_both("warning","CGPA NOT matched")

# Technical Skills
if technical_skills_match:
    languages_known = technical_skills_match.group("LANGUAGESKNOWN").replace("|", ",")
    web_tech = technical_skills_match.group("WEBTECHNOLOGIES")
    if web_tech:
        web_tech.replace("|",",")
    else:
        web_tech="None"    
    log_both("debug", f"Languages Known: {languages_known}")
    log_both("debug", f"Query Language: {technical_skills_match.group('QUERYLANGUAGE')}")
    log_both("debug", f"Web Technologies: {web_tech}")
else:
    log_both("warning","Technical skills NOT matched")
    languages_known = ""
    web_tech = ""

#creating dictionary
data = {
    "Name": basic_details_match.group("NAME") if basic_details_match else "",
    "Phone": basic_details_match.group("PHONENUMBER") if basic_details_match else "",
    "Email": basic_details_match.group("EMAILADDRESS") if basic_details_match else "",
    "CGPA": cgpa_match.group("CGPA") if cgpa_match else "",
    "Languages Known": languages_known,
    "Query Language": technical_skills_match.group("QUERYLANGUAGE") if technical_skills_match else "",
    "Web Technologies": web_tech
}

#creating dataframe
df = pd.DataFrame([data])
log_both("info","DataFrame created successfully")

#creating excel and saving
excel_path = r"C:\extraction from pdf\Extracted_Details.xlsx"
try:
    df.to_excel(excel_path, index=False)
    log_both("info",f"Excel created and details saved at {excel_path}")
except Exception as e:
    log_both("error",f"Failed to save Excel: {e}")
    raise
