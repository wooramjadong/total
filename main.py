import os
import sys
import logging
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from collector import TotalServiceCollector

# 한글 출력을 위한 인코딩 설정
sys.stdout.reconfigure(encoding='utf-8')

# 로깅 설정 (Processor용)
def setup_processor_logger():
    logger = logging.getLogger("TotalProcessor")
    logger.setLevel(logging.INFO)
    
    file_handler = logging.FileHandler("processor_log.txt", encoding='utf-8')
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_processor_logger()

# 구글 드라이브 업로드 함수
def upload_to_drive(file_path, folder_id):
    try:
        logger.info(f"Uploading file to Drive: {file_path}")
        SCOPES = ['https://www.googleapis.com/auth/drive.file']
        creds = service_account.Credentials.from_service_account_file(
            'credentials.json', scopes=SCOPES)
        service = build('drive', 'v3', credentials=creds)
        
        file_metadata = {
            'name': os.path.basename(file_path),
            'parents': [folder_id]
        }
        media = MediaFileUpload(file_path, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        
        file = service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        logger.info(f"File Uploaded Successfully! File ID: {file.get('id')}")
        return True
    except Exception as e:
        logger.error(f"Google Drive Upload Failed: {e}")
        return False

def main():
    logger.info("=== Processor Started ===")
    
    # Step 1: Collector 실행
    logger.info("Step 1: Running Collector...")
    try:
        collector = TotalServiceCollector()
        downloaded_file = collector.run()
        
        if downloaded_file:
            logger.info(f"Collector finished successfully. File path: {downloaded_file}")
            
            # Step 2: Google Drive Upload
            logger.info("Step 2: Uploading to Google Drive...")
            folder_id = "1jtDTdHLqDfORmaG16MrjVCZ494Mpq0G5" # 사용자가 제공한 폴더 ID
            
            if upload_to_drive(downloaded_file, folder_id):
                logger.info("All steps completed successfully.")
            else:
                logger.error("Step 2 Failed: Upload error.")
        else:
            logger.error("Step 1 Failed: No file downloaded.")
            
    except Exception as e:
        logger.error(f"Processor Error: {e}")

if __name__ == "__main__":
    main()
