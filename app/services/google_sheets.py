import os
import sqlite3

from config import Config


class GoogleSheetsService:
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']

    @staticmethod
    def is_configured():
        return bool(Config.GOOGLE_SHEET_ID) and os.path.exists(Config.GOOGLE_SHEETS_CREDENTIALS)

    @staticmethod
    def validate_student(student_id, telephone):
        """
        Validates student credentials against the member roster in Google Sheets.
        In mock mode, or when Sheets is not configured, checks local test data instead.
        A Sheets error fails closed: it never falls back to the test accounts.
        """
        if Config.MOCK_MODE or not GoogleSheetsService.is_configured():
            return GoogleSheetsService._mock_validate(student_id, telephone)

        try:
            # Imported lazily so mock mode works without the Google client libraries.
            from google.oauth2 import service_account
            from googleapiclient.discovery import build

            credentials = service_account.Credentials.from_service_account_file(
                Config.GOOGLE_SHEETS_CREDENTIALS, scopes=GoogleSheetsService.SCOPES
            )
            service = build('sheets', 'v4', credentials=credentials, cache_discovery=False)
            result = service.spreadsheets().values().get(
                spreadsheetId=Config.GOOGLE_SHEET_ID,
                range=Config.GOOGLE_SHEET_RANGE
            ).execute()
        except Exception as e:
            print(f"Google Sheets validation failed: {e}")
            return False

        student_id = str(student_id).strip()
        telephone = str(telephone).strip()
        for row in result.get('values', []):
            # Row columns: Student ID, Telephone Number
            if len(row) >= 2 and student_id == str(row[0]).strip() and telephone == str(row[1]).strip():
                return True
        return False

    @staticmethod
    def _mock_validate(student_id, telephone):
        """Mock mode only: accept the documented test accounts or seeded members."""
        test_accounts = [
            ("12345", "555-5555"),
            ("802000000", "7870000000"),
            ("802111222", "7875551234"),
            ("802333444", "7875555678"),
            ("123456789", "7875559999"),
        ]
        if (student_id, telephone) in test_accounts:
            return True

        try:
            conn = sqlite3.connect(Config.RADIUS_DB_PATH)
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT 1 FROM members WHERE student_id = ? AND telephone = ?",
                    (student_id, telephone),
                )
                return cursor.fetchone() is not None
            finally:
                conn.close()
        except sqlite3.Error as e:
            print(f"Mock validation check against DB failed: {e}")
            return False
