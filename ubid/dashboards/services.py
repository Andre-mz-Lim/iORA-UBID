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