# Document-Distribution-Pipeline

__Background__  
This project automates the generation and delivery of personalized notifications using structured data. It leverages document templates that are dynamically populated with recipient-specific information and distributed through configurable delivery channels.

__Deliverables__  
The final product generates customized documents and distributes them either via electronic communication or by securely transferring files to an external service for physical delivery.

## Prerequisites

List all items needed for the program to work

- Windows OS
- Task Scheduler
- KeePass database
  - database credentials stored securely
- Python (3.11.3)
  - pandas>=2.0.0 
  - SQLAlchemy>=2.0.8 
  - psycopg2>=2.9.6 
  - pykeepass>=4.0.3 
  - prefect==2.11.2 
  - paramiko>=3.2.0 
  - pypdf>=3.16.4

## Distribution

### Setup

List all packages/technologies needed to build the program

1. Download most recent python on C drive [latest version for Windows](https://www.python.org/downloads/)
2. Download the [latest release] and unzip.
3. Open a Windows Command Prompt Terminal
4. Change directory to the script folder

  ```
  cd project_directory
  ```

5. Create virtual environment

  ```
  python -m venv venv
  ```

6. Activate the virtual environment

  ```
  venv\Scripts\activate.bat
  ```

7. Install Python packages

  ```
  pip install -r requirements.txt
  ```

8. Create config.py and fill out with following paths

```
from pathlib import Path

############################################################################################################
# specified keepass file and key path for this project

KDBX_FILE = 
KEY_PATH = 

PDF_FILES_DIR = Path(__file__).parent.joinpath('pdf-files')
SQL_FILES_FOLDER = Path(__file__).parent.joinpath('sql-files')

```

9. Create/verify database schema and tables

10. To automate project, create tasks with Windows Task Scheduler directed at the bat files set to run at specified times


### Files

List important files to know about and how they work together

`config.py`
- Contains paths for KeePass file, key path, and file export folder

`analytics_platform_connection.py`
- Given kdbx file access, pulls credentials to create, test, and kill the database connection

`sftp_connection.py`
- used to send files to third party via sftp

`pdf_tools.py`
- contains functions to generate and fill pdfs and merge/send files via SFTP 

`email_sending_tools.py`
- contains functions to send emails with pdf attachments

`document_distribution.py`
- will query SQL database to generate and fill pdfs and send to TPAs via SFTP or email

`pdf-files`
- folder containing pdf templates to be filled out

`sql-files`
- folder containing sql files to query respective databases

### Methodology

1. Uses PyKeePass to connect to kdbx database for database, email, and SFTP credentials
2. connects to SQL connection to query data
3. generate, fill, and flatten all pdfs unique to each user
4. merge pdfs and send to Third Party via sftp for users who chose the physical copy option for their documents
5. send emails with pdf attachments to users who signed up for emails
