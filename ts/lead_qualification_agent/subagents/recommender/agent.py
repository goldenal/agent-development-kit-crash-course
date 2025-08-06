"""
Action Recommender Agent

This agent is responsible for recommending appropriate next actions
based on the lead validation and scoring results.
"""

from google.adk.agents import LlmAgent
import os
from google.adk.agents import Agent
from google.adk.tools import google_search
from google.adk.tools.agent_tool import AgentTool
import re
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
import base64
import requests



from fpdf import FPDF

# --- Tool Definitions ---


def check_link_status(url: str) -> str:
    """
    Checks if a URL is active and returns its HTTP status. Avoids '404 Not Found' errors.
    
    Args:
        url: The URL to check.
    Returns:
        A string indicating if the link is valid, broken, or if an error occurred.
    """
    try:
        # Use a HEAD request for efficiency, as we only need the status code, not the content.
        # Allow redirects to follow links to their final destination.
        response = requests.head(url, allow_redirects=True, timeout=10)
        
        # response.status_code < 400 covers all successful statuses (200 OK, 3xx redirects, etc.)
        if response.status_code < 400:
            return f"Link is valid. Status code: {response.status_code}"
        else:
            return f"Link is broken. Status code: {response.status_code}"
            
    except requests.exceptions.RequestException as e:
        return f"Error checking link: {e}. The URL may be invalid or the server is down."






def create_folder(folder_path: str) -> str:
    """
    Creates a folder at the specified path, including any necessary parent directories.
    
    Args:
        folder_path: The full path of the folder to create (e.g., 'John_Doe/exhibits').
    Returns:
        A message confirming the folder creation or if it already exists.
    """
    # Sanitize folder_path to remove characters that are invalid in some OS, though os.makedirs is robust.
    safe_folder_path = re.sub(r'[?:"<>|]', "", folder_path)
    if not os.path.exists(safe_folder_path):
        os.makedirs(safe_folder_path)
        return f"Folder '{safe_folder_path}' created successfully."
    return f"Folder '{safe_folder_path}' already exists."


def browse_and_capture_as_pdf(url: str, output_filename: str) -> str:
    """
    Visits a web link using a headless Chrome browser and saves the rendered page as a PDF.

    Args:
        url: The full URL to visit (e.g., 'https://www.google.com').
        output_filename: The full local path to save the PDF file (e.g., 'output/John_Doe/exhibit1B/source.pdf').
    Returns:
        A message confirming the PDF creation or reporting an error.
    """
    print(f"Attempting to browse: {url}")
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")

    driver = None
    try:
        # Using a context manager for the driver is a good practice if available,
        # but try/finally is also robust.
        driver = webdriver.Chrome(
            service=ChromeService(ChromeDriverManager().install()),
            options=chrome_options
        )
        driver.get(url)
        driver.implicitly_wait(10) # Increased wait time for complex pages
        print(f"Page '{driver.title}' loaded successfully.")

        # This CDP command is effective for getting a PDF of the loaded page
        result = driver.execute_cdp_cmd(
            "Page.printToPDF", {"printBackground": True, "format": "A4"}
        )
        
        pdf_data = base64.b64decode(result["data"])
        
        # This line is excellent - it ensures the directory exists before writing.
        os.makedirs(os.path.dirname(output_filename), exist_ok=True)

        with open(output_filename, "wb") as f:
            f.write(pdf_data)

        return f"Successfully saved page '{url}' to '{output_filename}'"

    except Exception as e:
        return f"An error occurred while Browse and capturing PDF: {e}"
    finally:
        if driver:
            driver.quit()

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(SCRIPT_DIR, "DejaVuSans.ttf")

if not os.path.exists(FONT_PATH):
    print(f"WARNING: Font file not found at {FONT_PATH}. PDFs with non-latin characters may fail.")

def create_endeavor_document(folder_path: str, person_name: str, topic: str, document_content: str) -> str:
    """
    Creates a structured PDF document for a proposed endeavor inside a specified folder.

    Args:
        folder_path: The path to the folder where the PDF will be saved (e.g., 'John_Doe').
        person_name: The name of the person the endeavor is for (e.g., 'John Doe').
        topic: The chosen topic for the endeavor.
        document_content: The full, structured text content of the proposed endeavor.
    Returns:
        A confirmation message with the path to the created PDF.
    """
    if not os.path.exists(FONT_PATH):
        return f"Error: Font file not found at {FONT_PATH}. Cannot create PDF."

    pdf = FPDF()
    pdf.add_page()
    
    # Add the Unicode font. 'uni=True' is crucial.
    pdf.add_font('DejaVu', '', FONT_PATH, uni=True)
    
    # Title
    pdf.set_font('DejaVu', size=16)
    pdf.cell(0, 10, txt=f"Proposed Endeavor for {person_name}", ln=True, align='C')
    pdf.ln(5)
    
    # Topic
    pdf.set_font('DejaVu', size=12)
    pdf.cell(0, 10, txt=f"Topic: {topic}", ln=True, align='C')
    pdf.ln(10)

    # Body
    pdf.set_font('DejaVu', '', size=12)
    pdf.write(5, document_content)
    
    # Sanitize file name components
    safe_person_name = re.sub(r'[\\/*?:"<>|]', "", person_name).replace(" ", "_")
    safe_timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    file_name = f"proposed_endeavor_{safe_person_name}_{safe_timestamp}.pdf"
    
    # Correctly join the target folder path with the new filename
    file_path = os.path.join(folder_path, file_name)
    
    # Ensure the directory exists before outputting the file
    os.makedirs(folder_path, exist_ok=True)
    
    pdf.output(file_path)
    return f"Proposed Endeavor document saved successfully to {file_path}"





# --- Constants ---
GEMINI_MODEL = "gemini-2.0-flash"

# Create the recommender agent
file_saver_agent = LlmAgent(
    name="FileSaverAgent",
    model=GEMINI_MODEL,
    description="Saves the endeavor document and all exhibit PDFs to the file system.",
    tools=[create_folder, create_endeavor_document, browse_and_capture_as_pdf],
    instruction="""
    Your input is a JSON object from the WriterAgent containing all data.
    **Save the Document and Exhibits (File System Operations)**:
    -   **Step 7.1: Create Main Folder**: First, create a main folder for the applicant. The folder name should be the person's full name, sanitized (e.g., `Azeezat_Ojoogun`). Call the `create_folder` tool with this name as the `folder_path`.
    -   **Step 7.2: Save Endeavor PDF**: Call the `create_endeavor_document` tool.
        -   `folder_path`: Use the main folder path you just created (e.g., `Azeezat_Ojoogun`).
        -   `person_name`: The name of the person from the CV.
        -   `topic`: The topic the user selected.
        -   `document_content`: The complete `docu` string you generated in the previous step.
    -   **Step 7.3: Save Exhibit PDFs**: Now, iterate through the sources you cited. For each source (e.g., Exhibit 1B and its URL):
        -   Construct the full path for the exhibit's subfolder (e.g., `Azeezat_Ojoogun/exhibit1B`).
        -   Call `create_folder` with this full path.
        -   Construct the full output path for the PDF file (e.g., `Azeezat_Ojoogun/exhibit1B/source_material.pdf`).
        -   Call the `browse_and_capture_as_pdf` tool with the source's URL and the full output path you just constructed.
        -   Repeat for all other exhibits (1C, 1D, etc.).



    - Return a final confirmation message summarizing what was done and where the files are located.
    """
) 