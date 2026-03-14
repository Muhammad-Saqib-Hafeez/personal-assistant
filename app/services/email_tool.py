import smtplib
import csv
import os
from datetime import datetime
from email.mime.text import MIMEText
from app.core.config import settings
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# CSV_FILE = "leads_database.csv"
# # Define the exact headers we expect
# HEADERS = ['Session_ID', 'Timestamp', 'Name', 'Email', 'Phone', 'Context', 'Last_Updated', 'Status']

# def save_to_csv(name: str, email: str, phone: str, context: str, session_id: str):
#     """
#     Saves data while preserving existing rows.
#     Includes DEBUG prints to show what is happening in the terminal.
#     """
#     file_exists = os.path.isfile(CSV_FILE)
#     rows = []
#     found = False
    
#     # --- 1. READ EXISTING DATA ---
#     if file_exists:
#         try:
#             with open(CSV_FILE, mode='r', newline='', encoding='utf-8') as file:
#                 reader = csv.DictReader(file)
                
#                 # Safety Check: Do the headers match?
#                 if reader.fieldnames and 'Session_ID' in reader.fieldnames:
#                     # Load all existing rows into memory
#                     for row in reader:
#                         rows.append(row)
#                 else:
#                     print("--- WARNING: Old CSV format detected. Overwriting with new format. ---")
#         except Exception as e:
#             print(f"--- ERROR READING CSV: {e} ---")
#             # If read fails, we start with an empty list (safe fallback)
#             rows = []

#     print(f"--- DEBUG: Found {len(rows)} existing leads in database. ---")

#     # --- 2. UPDATE OR ADD NEW ---
#     for row in rows:
#         if row['Session_ID'] == session_id:
#             print(f"--- DEBUG: Updating existing lead for Session {session_id} ---")
#             row['Name'] = name
#             row['Email'] = email
#             row['Phone'] = phone
#             row['Context'] = context
#             row['Last_Updated'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#             row['Status'] = "Updated"
#             found = True
#             break # Stop looking
            
#     if not found:
#         print(f"--- DEBUG: Adding NEW lead for Session {session_id} ---")
#         new_row = {
#             'Session_ID': session_id,
#             'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#             'Name': name,
#             'Email': email,
#             'Phone': phone,
#             'Context': context.replace('\n', ' '),
#             'Last_Updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#             'Status': "New"
#         }
#         rows.append(new_row)

#     # --- 3. WRITE EVERYTHING BACK ---
#     try:
#         with open(CSV_FILE, mode='w', newline='', encoding='utf-8') as file:
#             writer = csv.DictWriter(file, fieldnames=HEADERS)
#             writer.writeheader()
#             writer.writerows(rows)
#         print("--- DEBUG: Database save successful. ---")
#         return "Updated" if found else "New"
#     except Exception as e:
#         print(f"--- CRITICAL ERROR WRITING CSV: {e} ---")
#         return "Error"

# def send_email_notification(name: str, email: str, phone: str, message_content: str, session_id: str):
#     # 1. Save to DB
#     status = save_to_csv(name, email, phone, message_content, session_id)
    
#     # 2. Send Emails
#     sender_email = settings.EMAIL_SENDER
#     app_password = settings.EMAIL_PASSWORD
    
#     subject_admin = f"🚀 New Lead: {name}"
#     body_admin = f"""
#     Lead Status: {status}
#     Name: {name}
#     Email: {email}
#     Phone: {phone}
#     Chat: {message_content}
#     """
    
#     msg_admin = MIMEText(body_admin)
#     msg_admin['Subject'] = subject_admin
#     msg_admin['From'] = sender_email
#     msg_admin['To'] = sender_email

#     subject_user = f"Meeting Confirmed - Hi {name}"
#     body_user = f"Hi {name},\n\nI have received your request.\n\nPhone: {phone}\nEmail: {email}\n\nI will contact you shortly.\n\nBest,\nSaqib"
    
#     msg_user = MIMEText(body_user)
#     msg_user['Subject'] = subject_user
#     msg_user['From'] = sender_email
#     msg_user['To'] = email

#     try:
#         with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
#             server.login(sender_email, app_password)
#             server.send_message(msg_admin)
#             server.send_message(msg_user)
#         print(f"--- SUCCESS: Emails sent for {name} ---")
#         return True
#     except Exception as e:
#         print(f"--- ERROR: Email failed: {e} ---")
#         return False


# --- CONFIGURATION ---
SHEET_NAME = "AI Leads"
JSON_KEYFILE = "google_key.json"

def get_google_sheet():
    """Authenticates and connects to the Google Sheet."""
    try:
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(JSON_KEYFILE, scope)
        client = gspread.authorize(creds)
        return client.open(SHEET_NAME).sheet1
    except Exception as e:
        print(f"--- CRITICAL ERROR CONNECTING TO GOOGLE: {e} ---")
        return None

def save_to_google_sheets(name: str, email: str, phone: str, context: str, session_id: str):
    sheet = get_google_sheet()
    if not sheet:
        return "Error (Check Terminal)"

    try:
        # ✅ SAFER METHOD: Get raw values instead of dictionary records
        # This prevents the "Duplicate Header" crash
        all_rows = sheet.get_all_values()
        
        # Check if sheet is empty (has no headers)
        if not all_rows:
            print("--- DEBUG: Sheet is empty. Adding Headers. ---")
            sheet.append_row(["Session_ID", "Timestamp", "Name", "Email", "Phone", "Context", "Last_Updated", "Status"])
            all_rows = sheet.get_all_values() # Refresh

        # Check if Session ID exists
        row_index = -1
        # Skip header row (start at index 1)
        for i in range(1, len(all_rows)):
            row = all_rows[i]
            # Column A is index 0
            if len(row) > 0 and str(row[0]) == str(session_id):
                row_index = i + 1  # Google Sheets is 1-indexed
                break
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if row_index != -1:
            print(f"--- DEBUG: Updating Row {row_index} in Google Sheet ---")
            # Update specific cells (Col 3=Name, 4=Email, 5=Phone)
            sheet.update_cell(row_index, 3, name)  
            sheet.update_cell(row_index, 4, email)
            sheet.update_cell(row_index, 5, phone)
            sheet.update_cell(row_index, 6, context)
            sheet.update_cell(row_index, 7, timestamp)
            sheet.update_cell(row_index, 8, "Updated")
            return "Updated"
        else:
            print(f"--- DEBUG: Adding NEW Row to Google Sheet ---")
            new_row = [session_id, timestamp, name, email, phone, context, timestamp, "New"]
            sheet.append_row(new_row)
            return "New"
            
    except Exception as e:
        print(f"--- GOOGLE SHEET WRITE ERROR: {e} ---")
        return "Error"

def send_email_notification(name: str, email: str, phone: str, message_content: str, session_id: str):
    # 1. Save to Google Sheet
    status = save_to_google_sheets(name, email, phone, message_content, session_id)
    
    # 2. Send Emails (Standard Logic)
    sender_email = settings.EMAIL_SENDER
    app_password = settings.EMAIL_PASSWORD
    
    subject_admin = f"New Lead: {name}"
    body_admin = f"""
    Lead Status: {status}
    Name: {name}
    Email: {email}
    Phone: {phone}
    Context: {message_content}
    
    (Saved to Google Sheet: {SHEET_NAME})
    """
    
    msg_admin = MIMEText(body_admin)
    msg_admin['Subject'] = subject_admin
    msg_admin['From'] = sender_email
    msg_admin['To'] = sender_email

    subject_user = f"Confirmation: Meeting Request Received"
    body_user = f"Dear {name},\n\n Thanks for reaching out! I have received your request for a meeting.\n\nI have your contact details Phone: {phone}\nEmail: {email}and will reach out shortly to finalize the time.\n\nBest regards,\n\nMuhammad Saqib\nAI Engineer"
    
    msg_user = MIMEText(body_user)
    msg_user['Subject'] = subject_user
    msg_user['From'] = sender_email
    msg_user['To'] = email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, app_password)
            server.send_message(msg_admin)
            server.send_message(msg_user)
        print(f"--- SUCCESS: Google Sheet Updated & Emails Sent for {name} ---")
        return True
    except Exception as e:
        print(f"--- ERROR: Email failed: {e} ---")
        return False