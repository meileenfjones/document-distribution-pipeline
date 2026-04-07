import sys
import config
from pykeepass import PyKeePass
import pandas as pd
from analytics_platform_connection import AnalyticsPlatformConnection
from pdf_tools import generate_pdf, physicalMerge
from email_sending_tools import EmailSend
from sftp_connection import SftpConnection

##################################################################################
try:
    # connect to KeePass database
    keepass_db = PyKeePass(filename=config.KDBX_FILE, keyfile=config.KEY_PATH)
    # Connect to SQL database
    sql_production = AnalyticsPlatformConnection(keepass_db=keepass_db,keepass_entry=sql_credentials)
    sql_production.create_analytics_platform_connection(use_ssl=True)
    db_engine = sql_production.can_connect()
except:
    print("Failed connection to database")
    sql_production.kill_connection()
    sys.exit()

# generate pdf files for both email and physical copies
try:
    email_dictionary = {}
    file_count = generate_pdf(db_engine=db_engine, sql_file_path=path,
                              pdf_export_directory=config.PDF_EXPORTS_DIR, email_dictionary=email_dictionary)
    print(file_count)
    pickled_df = pd.DataFrame.from_dict(email_dictionary).T
    pickled_df.to_pickle("./email_df_.pkl")
except:
    print("Failure generating pdfs")
    log_dictionary = {
        'organization': org_name,
        'send_type': None,
        'entry_count': None,
        'failure_step': 'Failure generating pdfs',
        'is_uploaded': False
    }
    log = pd.DataFrame([log_dictionary])
    log.to_sql(con=db_engine, schema='apps_log', name='log', if_exists='append', index=False)
    sql_production.kill_connection()
    sys.exit()

# SFTP SECTION: merge files and send via SFTP
try:
    physical_pdf_list = [x for x in config.PDF_EXPORTS_DIR.joinpath('physical_copy').glob('*.pdf') if x.is_file()]
    log_dictionary = {
        'organization': org_name,
        'send_type': 'physical',
        'entry_count': len(physical_pdf_list),
        'failure_step': None,
        'is_uploaded': False
    }
    if len(physical_pdf_list) == 0:
        print('No physical pdfs')
        log_dictionary['failure_step'] = 'No physical pdfs'
    else:
        physical_merge_result = PDFMerge(pdf_list=physical_pdf_list,
                                                pdf_export_directory=config.PDF_EXPORTS_DIR)
        print(physical_merge_result)
        # send via SFTP
        SftpConnection(keepass_db=keepass_db, keepass_entry='physical',
                       file_directory=config.PDF_EXPORTS_DIR.joinpath('physical_copy'), file_extension='*.pdf')
        log_dictionary['is_uploaded'] = True
    log = pd.DataFrame([log_dictionary])
    log.to_sql(con=db_engine, schema='apps_log', name='log', if_exists='append', index=False)
except:
    print("Failure sending to SFTP")
    log_dictionary['failure_step'] = 'Failure sending to SFTP'
    log = pd.DataFrame([log_dictionary])
    log.to_sql(con=db_engine, schema='apps_log', name='log', if_exists='append', index=False)
    sql_production.kill_connection()
    sys.exit()

# EMAIL SEND: sending emails to users with pdf attachments
try:
    email_pdf_list = [x for x in config.PDF_EXPORTS_DIR.joinpath('email').glob('*.pdf') if x.is_file()]
    log_dictionary = {
        'organization': org_name,
        'send_type': 'Email',
        'entry_count': len(email_pdf_list),
        'failure_step': None,
        'is_uploaded': False
    }
    if len(email_pdf_list) == 0:
        print('No email pdfs')
        log_dictionary['failure_step'] = 'No email pdfs'
    else:
        email_results = EmailSend(keepass_db=keepass_db, pdf_export_directory=config.PDF_EXPORTS_DIR,
                                  email_dictionary=email_dictionary)
        print(email_results)
        pdf_leftovers = [x for x in config.PDF_EXPORTS_DIR.joinpath('email').glob('*.pdf') if x.is_file()]
        if len(pdf_leftovers) != 0:
            raise Exception
        else:
            log_dictionary['is_uploaded'] = True
except:
    print("Failure sending all pdfs via email")
    log_dictionary['failure_step'] = 'Failure sending all pdfs via email'
finally:
    pickled_df = pd.DataFrame.from_dict(email_dictionary).T
    pickled_df.to_pickle("./email_df_.pkl")
    log = pd.DataFrame([log_dictionary])
    log.to_sql(con=db_engine, schema='apps_log', name='log', if_exists='append', index=False)
    sql_production.kill_connection()
    sys.exit()
