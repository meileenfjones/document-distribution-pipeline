import config
import os
import pandas as pd
from datetime import datetime as dt
from pypdf import PdfReader, PdfWriter, constants
import shutil
import smtplib

##################################################################################

def generate_pdf(db_engine, sql_file_path, pdf_export_directory, email_dictionary):
    """
    Will generate, fill, and flatten GFE pdfs for all queried users
    :param db_engine: sqlalchemy engine used to query SQL databasae
    :param sql_file_path: path to sql file to fill out pdfs
    :param pdf_export_directory: directory where pdfs are being generated
    :param email_dictionary: empty dictionary that will get filled out and used later to send emails
    :return: Successfully merged and sent file via SFTP
    """
    users = pd.DataFrame({'encounterid': pd.Series(dtype='int'),
                             'userid': pd.Series(dtype='int'),
                             'location': pd.Series(dtype='str'),
                             'program': pd.Series(dtype='str'),
                             'language': pd.Series(dtype='str'),
                             'has_email': pd.Series(dtype='bool'),
                             'email': pd.Series(dtype='str'),
                             'txtAddress': pd.Series(dtype='str'),
                             'txtuserName': pd.Series(dtype='str'),
                             'txtuserDOB': pd.Series(dtype='str'),
                             'txtRequestedFor': pd.Series(dtype='str')
                             })


    with open(sql_file_path, 'r') as select_query:
        data = select_query.read()
        result = pd.read_sql(con=db_engine, sql=data)
        users = pd.concat([users, result], ignore_index=True)

    form_fields = ['txtAddressLine1', 'txtuserName', 'txtuserDOB']
    user_list = users.to_dict(orient='records')
    # generate, fill, and flatten all files to be used for email or physical_copy
    for user in user_list:

        writer = PdfWriter()
        # Template selection based on attributes
        if user['location'] == 'LOC1' and user['program'] == 'TYPE1' and user['language'] == 'English':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc1_type1_english.pdf'))
        elif user['location'] == 'LOC1' and user['program'] == 'TYPE1' and user['language'] == 'Spanish':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc1_type1_spanish.pdf'))

        elif user['location'] == 'LOC1' and user['program'] == 'TYPE2' and user['language'] == 'English':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc1_type2_english.pdf'))
        elif user['location'] == 'LOC1' and user['program'] == 'TYPE2' and user['language'] == 'Spanish':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc1_type2_spanish.pdf'))

        elif user['location'] == 'LOC1' and user['program'] == 'TYPE3' and user['language'] == 'English':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc1_type3_english.pdf'))
        elif user['location'] == 'LOC1' and user['program'] == 'TYPE3' and user['language'] == 'Spanish':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc1_type3_spanish.pdf'))

        # Second location group
        elif user['location'] == 'LOC2' and user['program'] == 'TYPE1' and user['language'] == 'English':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc2_type1_english.pdf'))
        elif user['location'] == 'LOC2' and user['program'] == 'TYPE1' and user['language'] == 'Spanish':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc2_type1_spanish.pdf'))

        elif user['location'] == 'LOC2' and user['program'] == 'TYPE2' and user['language'] == 'English':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc2_type2_english.pdf'))
        elif user['location'] == 'LOC2' and user['program'] == 'TYPE2' and user['language'] == 'Spanish':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc2_type2_spanish.pdf'))

        elif user['location'] == 'LOC2' and user['program'] == 'TYPE3' and user['language'] == 'English':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc2_type3_english.pdf'))
        elif user['location'] == 'LOC2' and user['program'] == 'TYPE3' and user['language'] == 'Spanish':
            reader = PdfReader(config.PDF_FILES_DIR.joinpath('loc2_type3_spanish.pdf'))

        encounter_id = user['encounterid']
        reader.add_form_topname(encounter_id)

        # fill and name letter
        writer.append(reader)
        # flatten letter
        writer.update_page_form_field_values(writer.pages[0], user, flags=constants.FieldFlag.READ_ONLY)
        pdf_name = f'Document - {encounter_id}.pdf'

        # export letter accordingly
        if user['has_email']:
            # creates the pdf
            with open(pdf_export_directory.joinpath('email').joinpath(pdf_name), "wb") as output_stream:
                writer.write(output_stream)

            if user['userid'] not in email_dictionary.keys():
                email_dictionary[user['userid']] = {
                    'name': user['txtuserName'],
                    'email': user['email'],
                    'language': user['language'],
                    'pdfs': [pdf_export_directory.joinpath('email').joinpath(pdf_name)],
                    'sent_email': 'FALSE'
                }
            else:
                email_dictionary[user['userid']]['pdfs'].append(
                    pdf_export_directory.joinpath('email').joinpath(pdf_name))
        elif not user['has_email']:
            with open(pdf_export_directory.joinpath('physical_copy').joinpath(pdf_name), "wb") as output_stream:
                writer.write(output_stream)
    return 'Number of pdfs generated: ' + str(users.shape[0])


def PDFMerge(pdf_list,pdf_export_directory):
    """
    Will merge pdfs
    :param pdf_list: list of pdfs to merge
    :param pdf_export_directory: directory where pdfs are being generated
    :return: Successfully merged file into {merged_pdf_name}
    """
    merger = PdfWriter()
    for pdf in pdf_list:
        merger.append(pdf)
        shutil.move(pdf, pdf_export_directory.joinpath('physical_copy').joinpath('unmerged_pdfs').joinpath(pdf.name))
    today = dt.today().strftime('%Y%m%d-%I%M%S%p')
    merged_pdf_name = f'Merged_Docs_{today}.pdf'
    merger.write(pdf_export_directory.joinpath('physical_copy').joinpath(merged_pdf_name))
    merger.close()

    # delete unmerged files that were created over a month ago
    unmerged_pdf_list = [x for x in
                         pdf_export_directory.joinpath('physical_copy').joinpath('unmerged_pdfs').glob('*.pdf') if
                         x.is_file()]
    for pdf in unmerged_pdf_list:
        modification_date = dt.fromtimestamp(os.path.getmtime(pdf))
        number_of_days = (dt.now() - modification_date).days
        if number_of_days > 31:
            os.remove(pdf)
    return f'Successfully merged file into {merged_pdf_name}'
