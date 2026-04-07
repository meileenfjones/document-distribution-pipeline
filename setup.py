import config

##################################################################################
print('Creating folders')
config.PDF_FILES_DIR.mkdir(exist_ok=True)
config.SQL_FILES_FOLDER.mkdir(exist_ok=True)
config.SQL_FILES.mkdir(exist_ok=True)
config.PDS_EXPORTS_DIR.mkdir(exist_ok=True)
config.PDS_EXPORTS_DIR.joinpath('physical_copy').mkdir(exist_ok=True)
config.PDS_EXPORTS_DIR.joinpath('physical_copy').joinpath('sent').mkdir(exist_ok=True)
config.PDS_EXPORTS_DIR.joinpath('physical_copy').joinpath('unmerged_pdfs').mkdir(exist_ok=True)
config.PDS_EXPORTS_DIR.joinpath('email').mkdir(exist_ok=True)
config.PDS_EXPORTS_DIR.joinpath('email').joinpath('sent').mkdir(exist_ok=True)
