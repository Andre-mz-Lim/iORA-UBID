#services.py
import io
import pandas as pd
import boto3
from django.conf import settings

s3 = boto3.client("s3", region_name=settings.AWS_S3_REGION_NAME)

DASHBOARD_PREFIXES = {
    "dashboard1": "dashboard 1/",
    "dashboard2": "dashboard 2/",
    "dashboard3": "dashboard 3/",
    "dashboard4": "dashboard 4/",
    "dashboard5": "dashboard 5/",
    "dashboard6": "dashboard 6/",
    "dashboard7": "dashboard 7/",
    "dashboard8": "dashboard 8/",
}


def list_dashboard_files(dashboard_key: str):
    """Return all S3 objects for a dashboard, newest first."""
    prefix = DASHBOARD_PREFIXES[dashboard_key]
    resp = s3.list_objects_v2(
        Bucket=settings.AWS_STORAGE_BUCKET_NAME,
        Prefix=prefix,
    )
    contents = resp.get("Contents", []) or []
    files = []
    for obj in contents:
        key = obj["Key"]
        if key.endswith("/"):
            continue
        files.append(
            {
                "key": key,
                "name": key.split("/")[-1],
                "last_modified": obj["LastModified"],
            }
        )

    files.sort(key=lambda x: x["last_modified"], reverse=True)
    return files


def load_excel_from_key(s3_key, sheet_name=0):
    """Load an Excel file from S3. Returns DataFrame or dict of DataFrames."""
    try:
        obj = s3.get_object(
            Bucket=settings.AWS_STORAGE_BUCKET_NAME,
            Key=s3_key
        )
        excel_data = obj['Body'].read()
        
        # Load Excel file
        if sheet_name is None:
            # Load all sheets and return as dict
            excel_file = pd.ExcelFile(io.BytesIO(excel_data))  # Changed: BytesIO → io.BytesIO
            return {sheet: pd.read_excel(excel_file, sheet_name=sheet) 
                    for sheet in excel_file.sheet_names}
        else:
            # Load single sheet
            return pd.read_excel(io.BytesIO(excel_data), sheet_name=sheet_name)  # Changed: BytesIO → io.BytesIO
            
    except Exception as e:
        raise ValueError(f"Failed to load Excel from S3: {e}")
    
# services.py

def send_invitation_email(recipient_email, invitation_link, first_name):
    """Sends invitation email via AWS SES using boto3."""
    ses = boto3.client("ses", region_name=settings.AWS_S3_REGION_NAME)
    
    subject = "Activate Your UBID Account"
    
    # The HTML content for the email
    body_html = f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6;">
            <h2 style="color: #2563eb;">Welcome to IORA UBID</h2>
            <p>Hi {first_name},</p>
            <p>An administrator has created an account for you. To get started, please click the button below to set your password and activate your account:</p>
            <div style="margin: 25px 0;">
                <a href="{invitation_link}" 
                   style="background-color: #2563eb; color: white; padding: 12px 25px; text-decoration: none; border-radius: 5px; font-weight: bold;">
                   Set Up Account
                </a>
            </div>
            <p>Alternatively, you can copy and paste this link into your browser:</p>
            <p>{invitation_link}</p>
            <p>Best regards,<br>The UBID Team</p>
        </body>
    </html>
    """

    try:
        ses.send_email(
            Source=settings.AWS_SES_FROM_EMAIL,
            Destination={'ToAddresses': [recipient_email]},
            Message={
                'Subject': {'Data': subject},
                'Body': {'Html': {'Data': body_html}}
            }
        )
        return True
    except Exception as e:
        print(f"SES Error: {e}")
        return False